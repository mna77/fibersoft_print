"""Turns a template (blocks + theme) and a document into print-ready HTML."""

import json
import re
from html import escape

import frappe
from frappe import _
from frappe.utils import cint, cstr, flt, get_url, getdate, money_in_words, nowdate, strip_html

from fibersoft_print import codes
from fibersoft_print.blocks import DEFAULT_THEME, FONTS, GOOGLE, PAPER_MM, STYLES

NUMERIC = ("Currency", "Float", "Int", "Percent")
PARTY_FIELDS = ("customer", "supplier", "party_name", "party", "employee", "lead", "student")
PARTY_NAME = {"customer": "customer_name", "supplier": "supplier_name", "employee": "employee_name", "lead": "lead_name", "party": "party_name"}


# ------------------------------------------------------------------ template loading
def template_dict(tpl):
	"""Accepts a Smart Print Template doc/name or a plain dict, returns a normalised dict."""
	if isinstance(tpl, str):
		tpl = frappe.get_cached_doc("Smart Print Template", tpl)
	from frappe.model.document import Document

	if isinstance(tpl, Document):
		tpl = tpl.as_dict()
	t = frappe._dict(tpl)
	t.layout = _json(t.get("layout") if t.get("layout") is not None else t.get("layout_json"), [])
	theme = dict(DEFAULT_THEME)
	theme.update(STYLES.get(t.get("style") or "", {}))
	theme.update(_json(t.get("theme") if t.get("theme") is not None else t.get("theme_json"), {}))
	t.theme = theme
	return t


def _json(v, default):
	if isinstance(v, (list, dict)):
		return v
	try:
		return json.loads(v) if v else default
	except ValueError:
		return default


# ------------------------------------------------------------------ public entry points
def fibersoft_smart_print(doc, template):
	"""Jinja method used by the synced Print Format."""
	from markupsafe import Markup

	try:
		return Markup(render(template, doc, standalone=False))
	except Exception:
		frappe.log_error(title=f"Smart print {template}")
		return Markup(f"<div style='color:#b91c1c'>{escape(_('Could not render template {0}').format(template))}</div>")


def render(tpl, doc, design=False, copies=None, watermark="auto", reprint=False, standalone=True, footer=True, web_fonts=False, browser=False):
	t = template_dict(tpl)
	if isinstance(doc, str):
		doc = frappe.get_doc(t.document_type, doc)
	labels = copies if copies is not None else [c.strip() for c in cstr(t.get("copies")).splitlines() if c.strip()]
	labels = labels or [None]
	ctx = Ctx(t, doc, design)
	wm = watermark_text(t, doc, watermark, reprint)
	pages = []
	for i, label in enumerate(labels):
		ctx.copy_index = i
		body = ctx.blocks(t.layout)
		badge = f'<div class="fsp-copyrow"><span class="fsp-copy">{escape(_(label))}</span></div>' if label else ""
		mark = f'<div class="fsp-wm"><span>{escape(wm)}</span></div>' if wm else ""
		brk = ' style="page-break-before:always"' if i else ""
		pages.append(f'<div class="fsp-sheet"{brk}>{mark}{badge}{body}</div>')
	foot = footer_html(t, ctx) if footer else ""
	html = f'<div class="fsp-doc{" fsp-design" if design else ""}">{"".join(pages)}{foot if design else ""}</div>'
	css = stylesheet(t)
	# web fonts only for screen; PDFs must never depend on internet access
	out = f"{fonts_link(t) if (web_fonts or design) else ''}<style>{css}</style>{html}"
	if not design and foot:
		out += foot
	if standalone:
		return page_shell(out, t, doc, browser)
	return out


def render_many(tpl, docs, browser=False, **kw):
	parts = []
	t = template_dict(tpl)
	for i, d in enumerate(docs):
		h = render(t, d, standalone=False, footer=(i == 0), **kw)
		parts.append(h if not i else f'<div style="page-break-before:always"></div>{h}')
	return page_shell("".join(parts), t, docs[0] if docs else None, browser)


def page_shell(inner, t, doc, browser=False):
	w, h = page_size(t)
	title = escape(cstr(doc.name if doc else t.get("template_name")))
	# an (empty) PDF header keeps the PDF engine from forcing its own 15mm top margin; @page is for browser printing
	return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title><style>'
		+ (f'@page {{ size: {w}mm {h}mm; margin: {flt(t.margin_top)}mm {flt(t.margin_right)}mm {flt(t.margin_bottom)}mm {flt(t.margin_left)}mm; }}' if browser else "")
		+ f'.visible-pdf {{ display: none; }} body {{ margin: 0; background: #fff; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}'
		f'@media screen {{ body {{ background: #eef1f6; padding: 14px 8px; }} .fsp-paper {{ box-sizing: border-box; width: {w}mm; min-height: {min(h, 297)}mm; margin: 0 auto; background: #fff; '
		f'padding: {flt(t.margin_top)}mm {flt(t.margin_right)}mm {flt(t.margin_bottom)}mm {flt(t.margin_left)}mm; box-shadow: 0 2px 10px rgba(15,23,42,.12); }} }}'
		f'</style></head><body><div id="header-html" class="visible-pdf"><div style="height:1px"></div></div><div class="fsp-paper">{inner}</div></body></html>')


def bottom_margin(t):
	return max(flt(t.margin_bottom), 12 if (cint(t.get("show_page_numbers")) or cstr(t.get("footer_text")).strip()) else 0)


def page_size(t):
	if t.get("paper_size") == "Custom":
		w, h = flt(t.page_width) or 210, flt(t.page_height) or 297
	else:
		w, h = PAPER_MM.get(t.get("paper_size") or "A4", PAPER_MM["A4"])
	if t.get("orientation") == "Landscape" and not cstr(t.get("paper_size")).startswith("Thermal"):
		w, h = h, w
	return w, h


def pdf_options(t):
	w, h = page_size(t)
	paper = t.get("paper_size") or "A4"
	if paper in ("A4", "A5", "A3", "Letter", "Legal"):
		opts = {"page-size": paper, "orientation": t.get("orientation") or "Portrait"}
	else:
		opts = {"page-width": f"{w}mm", "page-height": f"{h}mm"}
	opts.update({"margin-top": f"{flt(t.margin_top)}mm", "margin-bottom": f"{bottom_margin(t)}mm",
		"margin-left": f"{flt(t.margin_left) or 0.1}mm", "margin-right": f"{flt(t.margin_right) or 0.1}mm", "encoding": "UTF-8"})
	return opts


def watermark_text(t, doc, mode="auto", reprint=False):
	s = settings()
	if mode not in (None, "auto"):
		return cstr(mode)
	if reprint and cint(t.get("reprint_label")):
		return s.duplicate_text or "DUPLICATE"
	wm = t.get("watermark_mode") or "Status"
	if wm == "None":
		return ""
	if wm == "Custom":
		return cstr(t.get("watermark_text"))
	ds = cint(doc.get("docstatus"))
	if ds == 0 and doc.meta.is_submittable:
		return s.draft_text or "DRAFT"
	if ds == 2:
		return s.cancelled_text or "CANCELLED"
	return ""


def settings():
	try:
		return frappe.get_cached_doc("Smart Print Settings")
	except Exception:
		return frappe._dict()


def footer_html(t, ctx):
	txt = cstr(t.get("footer_text")).strip()
	nums = cint(t.get("show_page_numbers"))
	if not (txt or nums):
		return ""
	left = escape(ctx.jinja(txt)) if txt else ""
	right = f'{_("Page")} <span class="page"></span> {_("of")} <span class="topage"></span>' if nums else ""
	style = f"font-family:{FONTS.get(t.theme.get('font'), FONTS['Inter'])};font-size:7.5pt;color:{t.theme.get('muted')};display:flex;justify-content:space-between;border-top:1px solid {t.theme.get('line')};padding-top:4px;margin:0 {flt(t.margin_right)}mm 0 {flt(t.margin_left)}mm"
	if ctx.design:
		right = right.replace('<span class="page"></span>', "1").replace('<span class="topage"></span>', "1")
		return f'<div class="fsp-footer-preview" style="{style};margin:6mm 0 0">{f"<span>{left}</span>"}<span>{right}</span></div>'
	# `letter-head-footer` cancels the 15mm padding the PDF footer template adds
	style = style.replace("display:flex;justify-content:space-between;", "")
	return (f'<div id="footer-html" class="visible-pdf"><div class="letter-head-footer"><table style="{style};margin:0;width:100%;border-collapse:collapse">'
		f'<tr><td style="padding-top:3px">{left}</td><td style="text-align:right;padding-top:3px;white-space:nowrap">{right}</td></tr></table></div></div>')


def fonts_link(t):
	g = GOOGLE.get(t.theme.get("font"))
	return f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={g}&display=swap">' if g else ""


# ------------------------------------------------------------------ stylesheet
def stylesheet(t):
	th = t.theme
	font = FONTS.get(th.get("font"), FONTS["Inter"])
	size = flt(th.get("size")) or 9
	p, line, head_bg, head_c, muted, col = th["primary"], th["line"], th["head_bg"], th["head_color"], th["muted"], th["color"]
	r = cint(th.get("radius"))
	tbl = th.get("table") or "lines"
	thermal = cstr(t.get("paper_size")).startswith("Thermal")
	css = f"""
.fsp-doc {{ font-family: {font}; font-size: {size}pt; color: {col}; line-height: 1.4; position: relative; }}
.fsp-doc * {{ box-sizing: border-box; }}
.fsp-doc p {{ margin: 0 0 4px; }}
.fsp-sheet {{ position: relative; }}
.fsp-b {{ position: relative; margin-bottom: 4mm; page-break-inside: avoid; }}
.fsp-b.fsp-table, .fsp-b.fsp-columns, .fsp-b.fsp-text, .fsp-b.fsp-html {{ page-break-inside: auto; }}
.fsp-muted {{ color: {muted}; }}
.fsp-label {{ color: {muted}; font-size: 0.85em; }}
.fsp-h {{ font-weight: 700; color: {p}; font-size: 0.82em; letter-spacing: .06em; text-transform: uppercase; margin-bottom: 2px; }}
table.fsp-lay {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
table.fsp-lay > tbody > tr > td {{ vertical-align: top; padding: 0; }}
.fsp-header td {{ vertical-align: middle !important; }}
.fsp-header .fsp-co {{ font-size: 1.45em; font-weight: 700; color: {p}; line-height: 1.2; }}
.fsp-header.center {{ text-align: center; }}
.fsp-header .rt {{ text-align: right; }}
.fsp-title {{ border-bottom: 2px solid {p}; }}
.fsp-title td {{ vertical-align: bottom !important; padding-bottom: 2mm !important; }}
.fsp-title .tt {{ font-weight: 800; color: {p}; letter-spacing: .03em; {"text-transform: uppercase;" if th.get("title_case") == "upper" else ""} }}
.fsp-title .meta {{ text-align: right; }}
.fsp-title .num {{ font-weight: 700; font-size: 1.1em; }}
.fsp-kv {{ width: 100%; border-collapse: collapse; }}
.fsp-kv td {{ padding: 1px 6px 1px 0 !important; vertical-align: top; border: 0 !important; }}
.fsp-kv td.k {{ color: {muted}; white-space: nowrap; width: 1%; padding-right: 8px; }}
.fsp-kv td.v {{ font-weight: 600; }}
.fsp-kvtop td {{ padding-right: 8px !important; padding-bottom: 2mm !important; }}
.fsp-kvtop .v {{ font-weight: 600; }}
.fsp-party .nm {{ font-weight: 700; font-size: 1.1em; }}
table.fsp-t {{ width: 100%; border-collapse: collapse; }}
table.fsp-t thead {{ display: table-header-group; }}
table.fsp-t tr {{ page-break-inside: avoid; }}
table.fsp-t th {{ background: {head_bg}; color: {head_c}; font-weight: 700; text-align: left; padding: 5px 6px !important; line-height: 1.3; font-size: .88em; {"text-transform: uppercase; letter-spacing: .03em;" if not thermal else ""} }}
table.fsp-t td {{ padding: 4px 6px !important; vertical-align: top; line-height: 1.35; }}
table.fsp-t .r {{ text-align: right; white-space: nowrap; }} table.fsp-t .c {{ text-align: center; }}
table.fsp-t .sub {{ color: {muted}; font-size: .88em; }}
table.fsp-t tfoot td {{ font-weight: 700; border-top: 1.5px solid {col}; }}
table.fsp-t img {{ max-width: 18mm; max-height: 14mm; }}
table.fsp-t.grid th, table.fsp-t.grid td {{ border: 1px solid {line}; }}
table.fsp-t.lines td {{ border-bottom: 1px solid {line}; }}
table.fsp-t.zebra tbody tr:nth-child(even) td {{ background: {soft(p)}; }}
table.fsp-t.zebra td {{ border-bottom: 1px solid {line}; }}
table.fsp-t.minimal th {{ background: transparent; color: {muted}; border-bottom: 1.5px solid {col}; padding-left: 0; }}
table.fsp-t.minimal td {{ padding-left: 0; border-bottom: 1px dotted {line}; }}
table.fsp-t.boxed {{ border: 1.5px solid {col}; }} table.fsp-t.boxed th, table.fsp-t.boxed td {{ border-right: 1px solid {line}; }}
table.fsp-tot {{ border-collapse: collapse; margin-left: auto; }}
table.fsp-tot td {{ padding: 3px 6px !important; }}
table.fsp-tot td.v {{ text-align: right; font-weight: 600; white-space: nowrap; }}
table.fsp-tot tr.hl td {{ background: {p}; color: #fff; font-weight: 800; font-size: 1.08em; {"border-radius: 0;" if not r else ""} }}
table.fsp-tot tr.bd td {{ font-weight: 800; border-top: 1.5px solid {col}; }}
.fsp-words {{ font-size: .9em; margin-top: 3px; }}
.fsp-sign {{ margin-top: 12mm; }}
.fsp-sign td {{ padding: 0 6px !important; text-align: center; vertical-align: bottom !important; }}
.fsp-sign .ln {{ border-top: 1px solid {col}; padding-top: 3px; color: {muted}; font-size: .9em; }}
.fsp-stamp {{ display: inline-block; border: 2.5px solid currentColor; border-radius: 6px; padding: 2px 12px; font-weight: 900; font-size: 1.6em; letter-spacing: .12em; -webkit-transform: rotate(-8deg); transform: rotate(-8deg); }}
.fsp-copyrow {{ text-align: right; margin: -2mm 0 2mm; }}
.fsp-copy {{ display: inline-block; font-size: 7.5pt; color: {muted}; border: 1px solid {line}; border-radius: 10px; padding: 0 8px; background: #fff; }}
.fsp-wm {{ position: absolute; left: 0; right: 0; top: 70mm; text-align: center; pointer-events: none; z-index: 0; }}
.fsp-wm span {{ display: inline-block; font-size: 72pt; font-weight: 900; color: rgba(0,0,0,{flt(settings().get("watermark_opacity") or 8) / 100:.2f}); -webkit-transform: rotate(-30deg); transform: rotate(-30deg); letter-spacing: .1em; white-space: nowrap; }}
.fsp-divider {{ border: 0; margin: 0; }}
.fsp-terms {{ font-size: .9em; }}
.fsp-code svg {{ max-width: 100%; }}
"""
	if thermal:
		css += ".fsp-doc { font-size: %spt; } .fsp-b { margin-bottom: 2mm; }" % size
	return css


def soft(hex_color):
	try:
		h = hex_color.lstrip("#")
		r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
		return f"rgba({r},{g},{b},.06)"
	except Exception:
		return "#f9fafb"


# ------------------------------------------------------------------ rendering context
class Ctx:
	def __init__(self, t, doc, design=False):
		self.t, self.doc, self.design, self.th = t, doc, design, t.theme
		self.meta = doc.meta
		self.copy_index = 0
		self._company = None

	# ---------------------------------------------------------- helpers
	def blocks(self, items):
		return "".join(self.block(b) for b in items or [] if isinstance(b, dict))

	def block(self, b):
		bt = b.get("type")
		fn = getattr(self, f"b_{bt}", None)
		if not fn:
			return ""
		visible = self.condition(b.get("cond"))
		if not visible and not self.design:
			return ""
		try:
			inner = fn(b.get("props") or {}, b)
		except Exception as e:
			frappe.log_error(title=f"Smart print block {bt}", message=frappe.get_traceback())
			inner = f'<div style="color:#b91c1c;font-size:8pt">{escape(bt)}: {escape(str(e))}</div>' if self.design else ""
		if inner is None or (inner == "" and not self.design):
			return ""
		if inner == "" and self.design:
			inner = f'<div class="fsp-empty-note">{escape(_("{0} (empty for this document)").format(_(bt.replace("_", " ").title())))}</div>'
		cls = f"fsp-b fsp-{bt}" + ("" if visible else " fsp-hidden")
		attr = f' data-bid="{escape(cstr(b.get("id")))}"' if self.design else ""
		return f'<div class="{cls}"{attr} style="{self.style(b.get("style") or {}, bt)}">{inner}</div>'

	def style(self, s, bt=None):
		out = []
		if s.get("font_size"):
			out.append(f"font-size:{flt(s['font_size'])}pt")
		if cint(s.get("bold")):
			out.append("font-weight:700")
		if cint(s.get("italic")):
			out.append("font-style:italic")
		if cint(s.get("uppercase")):
			out.append("text-transform:uppercase")
		if s.get("align") in ("left", "center", "right", "justify"):
			out.append(f"text-align:{s['align']}")
		if s.get("color"):
			out.append(f"color:{_safe_color(s['color'])}")
		if s.get("bg"):
			out.append(f"background:{_safe_color(s['bg'])}")
		bc = _safe_color(s.get("border_color") or self.th.get("line"))
		bd = s.get("border")
		if bd == "box":
			out.append(f"border:1px solid {bc}")
		elif bd in ("top", "bottom", "left"):
			out.append(f"border-{bd}:1px solid {bc}")
		if s.get("padding") not in (None, ""):
			out.append(f"padding:{flt(s['padding'])}mm")
		if s.get("margin_top") not in (None, ""):
			out.append(f"margin-top:{flt(s['margin_top'])}mm")
		if s.get("margin_bottom") not in (None, ""):
			out.append(f"margin-bottom:{flt(s['margin_bottom'])}mm")
		if s.get("radius"):
			out.append(f"border-radius:{flt(s['radius'])}px")
		if bt == "page_break" and not self.design:
			out.append("page-break-after:always;margin:0")
		return ";".join(out)

	def condition(self, c):
		if not c or not c.get("field"):
			return True
		op = c.get("op") or "set"
		v = self.value(c["field"])
		target = cstr(c.get("value"))
		if op == "set":
			return bool(v) and v != 0
		if op == "not set":
			return not v
		if op == "in":
			return cstr(v) in [x.strip() for x in target.split(",")]
		if op in (">", "<", ">=", "<="):
			a, b = flt(v), flt(target)
			return {">": a > b, "<": a < b, ">=": a >= b, "<=": a <= b}[op]
		if op == "!=":
			return cstr(v) != target
		return cstr(v) == target

	def value(self, field, row=None):
		"""Raw value. Supports link.field (e.g. customer.tax_id)."""
		src = row or self.doc
		if "." in field:
			link, target = field.split(".", 1)
			df = src.meta.get_field(link)
			lv = src.get(link)
			if df and df.fieldtype == "Link" and lv:
				return frappe.db.get_value(df.options, lv, target)
			return None
		return src.get(field)

	def fmt(self, field, row=None):
		"""Formatted, HTML-safe value."""
		src = row or self.doc
		if "." in field:
			v = self.value(field, row)
			return escape(cstr(v)) if v is not None else ""
		df = src.meta.get_field(field)
		v = src.get(field)
		if v in (None, ""):
			return ""
		if not df:
			if field in ("creation", "modified"):
				return escape(frappe.format(v, {"fieldtype": "Datetime"}))
			if field in ("owner", "modified_by"):
				return escape(frappe.utils.get_fullname(v))
			return escape(cstr(v))
		ft = df.fieldtype
		if ft == "Check":
			return _("Yes") if cint(v) else _("No")
		if ft in ("Text Editor", "HTML Editor"):
			v = cstr(v)
			return v if re.search(r"<(p|br|div|ul|ol|li|table|b|strong|span)\b", v, re.I) else escape(v).replace("\n", "<br>")
		if ft in ("Attach Image", "Image"):
			url = v if ft == "Attach Image" else self.value(df.options, row) if df.options else ""
			return f'<img src="{escape(abs_url(url))}" style="max-width:100%">' if url else ""
		if ft in ("Small Text", "Text", "Long Text", "Code") or field.endswith("_display"):
			return cstr(v) if "<br" in cstr(v) or "<p" in cstr(v) else escape(cstr(v)).replace("\n", "<br>")
		if ft in NUMERIC or ft in ("Date", "Datetime", "Time", "Duration"):
			return escape(cstr(src.get_formatted(field, doc=self.doc if row else None)))
		if ft == "Link" and df.options:
			title = None
			try:
				meta = frappe.get_meta(df.options)
				if meta.show_title_field_in_link and meta.title_field:
					title = frappe.db.get_value(df.options, v, meta.title_field)
			except Exception:
				pass
			return escape(cstr(title or v))
		return escape(cstr(v))

	def label(self, field, meta=None, given=None):
		if given:
			return escape(_(given))
		meta = meta or self.meta
		if "." in field:
			field = field.split(".", 1)[1]
		df = meta.get_field(field)
		if df:
			return escape(_(df.label or field))
		return escape(_({"name": "Number", "owner": "Created By", "creation": "Created On", "modified": "Last Updated"}.get(field, field.replace("_", " ").title())))

	def jinja(self, text):
		if not text or "{" not in text:
			return text or ""
		try:
			return frappe.render_template(text, {"doc": self.doc, "copy": self.copy_index})
		except Exception as e:
			return f"[{escape(str(e))[:120]}]" if self.design else ""

	def company(self):
		if self._company is not None:
			return self._company
		c = frappe._dict()
		name = self.doc.get("company") or frappe.defaults.get_user_default("Company") or frappe.defaults.get_global_default("company")
		if not name and frappe.db.table_exists("Company"):
			name = frappe.db.get_value("Company", {}, "name")
		if name and frappe.db.exists("DocType", "Company") and frappe.db.exists("Company", name):
			co = frappe.get_cached_doc("Company", name)
			c.update(name=co.get("company_name") or name, logo=co.get("company_logo"), phone=co.get("phone_no"), email=co.get("email"),
				website=co.get("website"), tax_id=co.get("tax_id"))
			addr = frappe.db.sql("""select a.address_line1, a.address_line2, a.city, a.state, a.pincode, a.country, a.phone, a.email_id
				from `tabAddress` a join `tabDynamic Link` dl on dl.parent = a.name and dl.parenttype='Address'
				where dl.link_doctype='Company' and dl.link_name=%s and coalesce(a.disabled,0)=0
				order by a.is_primary_address desc, a.modified desc limit 1""", name, as_dict=True)
			if addr:
				a = addr[0]
				c.address = ", ".join(x for x in (a.address_line1, a.address_line2) if x)
				c.address2 = ", ".join(x for x in (a.city, a.state, a.pincode, a.country) if x)
				c.phone = c.phone or a.phone
				c.email = c.email or a.email_id
		else:
			c.name = name or ""
		self._company = c
		return c

	# ---------------------------------------------------------- blocks
	def b_columns(self, p, b):
		cols = b.get("children") or []
		ratio = [flt(x) or 1 for x in cstr(p.get("ratio") or "1:1").split(":")]
		while len(ratio) < len(cols):
			ratio.append(1)
		total = sum(ratio[: len(cols)]) or 1
		gap = flt(p.get("gap") if p.get("gap") not in (None, "") else 6)
		out = []
		for i, col in enumerate(cols):
			w = 100 * ratio[i] / total
			pad = f"padding-left:{gap / 2}mm;" if i else ""
			pad += f"padding-right:{gap / 2}mm;" if i < len(cols) - 1 else ""
			inner = self.blocks(col)
			if self.design:
				inner = inner or f'<div class="fsp-drop-empty">{escape(_("Drop blocks here"))}</div>'
				attr = f' data-col="{escape(cstr(b.get("id")))}:{i}"'
			else:
				attr = ""
			out.append(f'<td class="fsp-col"{attr} style="width:{w:.3f}%;{pad}">{inner}</td>')
		if cstr(self.t.get("paper_size")).startswith("Thermal"):
			return "".join(f'<table class="fsp-lay fsp-cols"><tr>{c}</tr></table>' for c in out)
		return f'<table class="fsp-lay fsp-cols"><tr>{"".join(out)}</tr></table>'

	def b_divider(self, p, b):
		return f'<hr class="fsp-divider" style="border-top:{max(cint(p.get("thickness")) or 1, 1)}px {p.get("line") or "solid"} {_safe_color(p.get("color") or self.th["line"])}">'

	def b_spacer(self, p, b):
		return f'<div style="height:{flt(p.get("height")) or 6}mm"></div>'

	def b_page_break(self, p, b):
		return f'<div class="fsp-pb-design">{escape(_("Page break"))}</div>' if self.design else '<div></div>'

	def b_header(self, p, b):
		c = self.company()
		logo = cstr(p.get("logo_url")) or c.get("logo")
		logo_html = f'<img src="{escape(abs_url(logo))}" style="height:{flt(p.get("logo_height")) or 16}mm;max-width:70mm;object-fit:contain">' if cint(p.get("logo", 1)) and logo else ""
		lines = []
		if cint(p.get("show_name", 1)) and c.get("name"):
			lines.append(f'<div class="fsp-co">{escape(c.name)}</div>')
		if p.get("tagline"):
			lines.append(f'<div class="fsp-muted">{escape(p["tagline"])}</div>')
		if cint(p.get("show_address", 1)):
			for a in (c.get("address"), c.get("address2")):
				if a:
					lines.append(f"<div>{escape(a)}</div>")
		if cint(p.get("show_contact", 1)):
			bits = [escape(x) for x in (c.get("phone"), c.get("email"), c.get("website")) if x]
			if bits:
				lines.append(f'<div class="fsp-muted">{" · ".join(bits)}</div>')
		if cint(p.get("show_tax_id", 1)) and c.get("tax_id"):
			lines.append(f'<div>{escape(_("Tax ID"))}: <b>{escape(c.tax_id)}</b></div>')
		if not lines and not logo_html:
			return "" if not self.design else f'<div class="fsp-muted">{escape(_("Company details appear here"))}</div>'
		lay = p.get("layout") or "split"
		if lay == "center":
			return f'<div class="fsp-header center"><div>{logo_html}</div><div>{"".join(lines)}</div></div>'
		if lay == "left":
			lw = f"{(flt(p.get('logo_height')) or 16) * 3 + 6:.0f}mm" if logo_html else "1px"
			return f'<table class="fsp-lay fsp-header"><tr><td style="width:{lw}">{logo_html}</td><td>{"".join(lines)}</td></tr></table>'
		return f'<table class="fsp-lay fsp-header"><tr><td>{logo_html or "".join(lines[:1])}</td><td class="rt">{"".join(lines[0 if logo_html else 1:])}</td></tr></table>'

	def b_title(self, p, b):
		text = self.jinja(p.get("text")) or _(self.doc.doctype)
		meta = []
		if cint(p.get("show_number", 1)):
			meta.append(f'<div class="num">{escape(cstr(self.doc.name))}</div>')
		if cint(p.get("show_date", 1)):
			for f in ("posting_date", "transaction_date", "date", "schedule_date"):
				if self.doc.get(f):
					meta.append(f'<div class="fsp-muted">{self.label(f)}: <b>{self.fmt(f)}</b></div>')
					break
		if cint(p.get("show_status")) and self.doc.get("status"):
			meta.append(f'<div class="fsp-muted">{escape(_(self.doc.status))}</div>')
		if cstr(self.t.get("paper_size")).startswith("Thermal"):
			return f'<div class="fsp-title" style="text-align:center;padding-bottom:2mm"><div class="tt" style="font-size:{flt(p.get("size")) or 11}pt">{escape(text)}</div>{"".join(meta)}</div>'
		return f'<table class="fsp-lay fsp-title"><tr><td class="tt" style="font-size:{flt(p.get("size")) or 16}pt;width:58%">{escape(text)}</td><td class="meta">{"".join(meta)}</td></tr></table>'

	def party_field(self, p):
		pf = p.get("party_field") or "auto"
		if pf != "auto":
			return pf
		for f in PARTY_FIELDS:
			if self.meta.get_field(f) and self.doc.get(f):
				return f
		for f in PARTY_FIELDS:
			if self.meta.get_field(f):
				return f
		return None

	def b_party(self, p, b):
		pf = self.party_field(p)
		if not pf:
			return ""
		nm_field = PARTY_NAME.get(pf)
		name = self.doc.get(nm_field) if nm_field and self.meta.get_field(nm_field) else None
		name = name or self.doc.get("customer_name") or self.doc.get("supplier_name") or self.doc.get(pf)
		if not name:
			return ""
		af = p.get("address_field") or "auto"
		if af == "auto":
			af = next((f for f in ("address_display", "shipping_address", "supplier_address_display", "billing_address") if self.meta.get_field(f) and self.doc.get(f)), None)
		out = [f'<div class="fsp-h">{escape(_(p.get("title") or "Bill To"))}</div>', f'<div class="nm">{escape(cstr(name))}</div>']
		if af and self.doc.get(af):
			out.append(f"<div>{self.fmt(af)}</div>")
		if cint(p.get("show_contact", 1)):
			bits = [self.fmt(f) for f in ("contact_display", "contact_mobile", "contact_email") if self.meta.get_field(f) and self.doc.get(f)]
			if bits:
				out.append(f'<div class="fsp-muted">{" · ".join(bits)}</div>')
		if cint(p.get("show_tax_id", 1)):
			tax = self.doc.get("tax_id")
			if not tax:
				df = self.meta.get_field(pf)
				if df and df.fieldtype == "Link" and frappe.get_meta(df.options).get_field("tax_id"):
					tax = frappe.db.get_value(df.options, self.doc.get(pf), "tax_id")
			if tax:
				out.append(f'<div>{escape(_("Tax ID"))}: <b>{escape(cstr(tax))}</b></div>')
		return f'<div class="fsp-party">{"".join(out)}</div>'

	def b_fields(self, p, b):
		items = []
		for f in p.get("fields") or []:
			fn = f.get("field") if isinstance(f, dict) else f
			if not fn:
				continue
			v = self.fmt(fn)
			if not v and cint(p.get("hide_empty", 1)) and not self.design:
				continue
			items.append((self.label(fn, given=f.get("label") if isinstance(f, dict) else None), v or ("—" if self.design else "")))
		if not items:
			return ""
		cols = min(max(cint(p.get("columns")) or 1, 1), 4)
		if p.get("label_position") == "top":
			rows = [items[i : i + cols] for i in range(0, len(items), cols)]
			return "".join(f'<table class="fsp-lay fsp-kvtop"><tr>{"".join(f"<td><div class=fsp-label>{k}</div><div class=v style=font-weight:600>{v}</div></td>" for k, v in r)}{"<td></td>" * (cols - len(r))}</tr></table>' for r in rows)
		per = -(-len(items) // cols)
		groups = [items[i * per : (i + 1) * per] for i in range(cols)]
		nw = lambda v: ' style="white-space:nowrap"' if len(strip_html(v)) <= 16 else ""
		tables = [f'<table class="fsp-kv">{"".join(f"<tr><td class=k>{k}</td><td class=v{nw(v)}>{v}</td></tr>" for k, v in g)}</table>' for g in groups if g]
		if len(tables) == 1:
			return tables[0]
		return f'<table class="fsp-lay"><tr>{"".join(f"<td style=padding-right:4mm>{t}</td>" for t in tables)}</tr></table>'

	def b_field(self, p, b):
		fn = p.get("field")
		if not fn:
			return "" if not self.design else f'<div class="fsp-muted">{escape(_("Choose a field"))}</div>'
		v = self.fmt(fn)
		if not v:
			return ""
		lab = f'<span class="fsp-label">{self.label(fn, given=p.get("label"))}: </span>' if cint(p.get("show_label", 1)) else ""
		return f"{lab}{v}"

	def b_table(self, p, b):
		tf = p.get("table") or next((d.fieldname for d in self.meta.get_table_fields()), None)
		if not tf:
			return ""
		df = self.meta.get_field(tf)
		if not df:
			return ""
		cmeta = frappe.get_meta(df.options)
		rows = self.doc.get(tf) or []
		cols = [c for c in (p.get("columns") or []) if c.get("field")]
		if not cols:
			cols = [{"field": d.fieldname} for d in cmeta.fields if d.in_list_view][:6]
		head, widths = [], []
		sr = cint(p.get("sr", 1))
		if sr:
			head.append('<th class="c" style="width:6%">#</th>')
		info = []
		for c in cols:
			cdf = cmeta.get_field(c["field"])
			num = bool(cdf and cdf.fieldtype in NUMERIC)
			al = c.get("align") or ("right" if num else "left")
			cls = {"right": "r", "center": "c"}.get(al, "")
			w = f'style="width:{flt(c["width"])}%"' if flt(c.get("width")) else ""
			head.append(f'<th class="{cls}" {w}>{self.label(c["field"], cmeta, c.get("label"))}</th>')
			info.append((c, cdf, num, cls))
		body = []
		totals = [0.0] * len(info)
		for i, row in enumerate(rows, 1):
			tds = [f'<td class="c">{i}</td>'] if sr else []
			for k, (c, cdf, num, cls) in enumerate(info):
				v = self.fmt(c["field"], row)
				if c.get("sub"):
					sv = self.fmt(c["sub"], row)
					if sv and strip_html(sv) != strip_html(v):
						v += f'<div class="sub">{sv}</div>'
				if num:
					totals[k] += flt(row.get(c["field"]))
				tds.append(f'<td class="{cls}">{v}</td>')
			body.append(f"<tr>{''.join(tds)}</tr>")
		if not rows:
			n = len(info) + (1 if sr else 0)
			body.append(f'<tr><td colspan="{n}" class="c fsp-muted">{escape(_(p.get("empty_text") or "No rows"))}</td></tr>')
		foot = ""
		if cint(p.get("total_row")) and rows:
			tds = [f"<td>{escape(_('Total'))}</td>"] if sr else []
			first = not sr
			for k, (c, cdf, num, cls) in enumerate(info):
				if num and cdf.fieldtype != "Percent" and c["field"] not in ("rate", "price_list_rate", "base_rate", "discount_percentage"):
					val = frappe.format(totals[k], cdf, doc=rows[0])
					tds.append(f'<td class="{cls}">{escape(cstr(val))}</td>')
				else:
					tds.append(f"<td>{escape(_('Total')) if first else ''}</td>")
				first = False
			foot = f"<tfoot><tr>{''.join(tds)}</tr></tfoot>"
		style = p.get("table_style") or self.th.get("table") or "lines"
		return f'<table class="fsp-t {escape(style)}"><thead><tr>{"".join(head)}</tr></thead><tbody>{"".join(body)}</tbody>{foot}</table>'

	def b_totals(self, p, b):
		rows = [r for r in (p.get("rows") or []) if r.get("field")]
		if not rows:
			d = self.doc
			auto = []
			if self.meta.get_field("discount_amount") and flt(d.get("discount_amount")):
				auto.append("total")
			auto += ["net_total", "discount_amount", "total_taxes_and_charges", "grand_total"]
			if flt(d.get("rounded_total")) and flt(d.get("rounded_total")) != flt(d.get("grand_total")):
				auto.append("rounded_total")
			if not self.meta.get_field("net_total") and self.meta.get_field("total"):
				auto.insert(0, "total")
			rows = [{"field": f} for f in auto if self.meta.get_field(f)]
		trs = []
		shown = []
		for r in rows:
			v = self.doc.get(r["field"]) if "." not in r["field"] else self.value(r["field"])
			if cint(p.get("hide_zero", 1)) and not flt(v):
				continue
			shown.append(r)
		for i, r in enumerate(shown):
			last = i == len(shown) - 1
			cls = "hl" if last and cint(p.get("highlight_last", 1)) else ("bd" if cint(r.get("bold")) else "")
			trs.append(f'<tr class="{cls}"><td>{self.label(r["field"], given=r.get("label"))}</td><td class="v">{self.fmt(r["field"]) or "—"}</td></tr>')
		words = ""
		if cint(p.get("in_words", 1)):
			w = self.doc.get("in_words") if self.meta.get_field("in_words") else None
			if not w:
				amt = self.doc.get("rounded_total") or self.doc.get("grand_total")
				if amt:
					try:
						w = money_in_words(amt, self.doc.get("currency"))
					except Exception:
						w = None
			if w:
				words = f'<div class="fsp-words"><span class="fsp-label">{escape(_("In words"))}:</span> <b>{escape(cstr(w))}</b></div>'
		if not trs and not words:
			return ""
		width = min(max(cint(p.get("width")) or 50, 30), 100)
		return f'<table class="fsp-tot" style="width:{width}%">{"".join(trs)}</table>{words}'

	def b_terms(self, p, b):
		fn = p.get("field") or "terms"
		v = self.fmt(fn) if self.meta.get_field(fn) else ""
		if not v:
			return ""
		title = f'<div class="fsp-h">{escape(_(p["title"]))}</div>' if p.get("title") else ""
		return f'<div class="fsp-terms">{title}{v}</div>'

	def b_text(self, p, b):
		return self.jinja(p.get("html") or "")

	b_bank = b_text
	b_html = b_text

	def b_image(self, p, b):
		url = self.value(p["field"]) if p.get("source") == "field" and p.get("field") else p.get("url")
		if not url:
			return "" if not self.design else f'<div class="fsp-muted">{escape(_("Choose an image"))}</div>'
		al = p.get("align") or "left"
		return f'<div style="text-align:{al}"><img src="{escape(abs_url(url))}" style="width:{flt(p.get("width")) or 40}mm;max-width:100%"></div>'

	def b_qr(self, p, b):
		mode = p.get("content") or "doc_url"
		if mode == "field" and p.get("field"):
			text = cstr(self.value(p["field"]))
		elif mode == "custom":
			text = strip_html(cstr(self.jinja(p.get("custom")))).strip()
		else:
			text = get_url(f"/app/{frappe.scrub(self.doc.doctype).replace('_', '-')}/{self.doc.name}")
		if not text:
			return ""
		cap = f'<div class="fsp-muted" style="font-size:7pt">{escape(self.jinja(p["caption"]))}</div>' if p.get("caption") else ""
		return f"{codes.qr_svg(text, flt(p.get('size')) or 24)}{cap}"

	def b_barcode(self, p, b):
		text = cstr(self.value(p.get("field") or "name"))
		if not text:
			return ""
		return codes.code128_svg(text, flt(p.get("height")) or 12, cint(p.get("show_text", 1)))

	def b_signature(self, p, b):
		labels = [l for l in (p.get("labels") or []) if cstr(l).strip()]
		if not labels:
			return ""
		cells = []
		for i, l in enumerate(labels):
			who = escape(frappe.utils.get_fullname(self.doc.owner)) if i == 0 and cint(p.get("show_user")) else "&nbsp;"
			cells.append(f'<td><div style="min-height:5mm">{who}</div><div class="ln">{escape(_(l))}</div></td>')
		return f'<table class="fsp-lay fsp-sign"><tr>{"".join(cells)}</tr></table>'

	def b_stamp(self, p, b):
		if p.get("mode") == "custom":
			text, color = cstr(p.get("text")), p.get("color") or self.th["primary"]
		else:
			text, color = status_stamp(self.doc)
			if p.get("color"):
				color = p["color"]
		if not text:
			return "" if not self.design else f'<div class="fsp-muted">{escape(_("Stamp shows the payment status (none for this document)"))}</div>'
		return f'<div style="text-align:{p.get("align") or "right"}"><span class="fsp-stamp" style="color:{_safe_color(color)}">{escape(_(text))}</span></div>'


def status_stamp(doc):
	ds = cint(doc.get("docstatus"))
	s = settings()
	if ds == 2:
		return (s.get("cancelled_text") or "CANCELLED"), "#dc2626"
	if ds == 0 and doc.meta.is_submittable:
		return (s.get("draft_text") or "DRAFT"), "#d97706"
	if doc.meta.get_field("outstanding_amount"):
		if flt(doc.get("outstanding_amount")) <= 0:
			return (s.get("paid_text") or "PAID"), "#16a34a"
		if doc.get("due_date") and getdate(doc.due_date) < getdate(nowdate()):
			return "OVERDUE", "#dc2626"
		return "UNPAID", "#d97706"
	st = cstr(doc.get("status"))
	return (st.upper(), "#2563eb") if st else ("", "")


def abs_url(url):
	"""Local files are embedded so PDFs never need to fetch them over the network."""
	url = cstr(url)
	if url.startswith("/files/") or url.startswith("/private/files/"):
		cache = getattr(frappe.local, "fsp_img", None)
		if cache is None:
			cache = frappe.local.fsp_img = {}
		if url in cache:
			return cache[url]
		try:
			import base64
			import mimetypes
			import os

			path = frappe.get_site_path(url.lstrip("/")) if url.startswith("/private/") else frappe.get_site_path("public", url.lstrip("/"))
			if os.path.getsize(path) < 3 * 1024 * 1024:
				mime = mimetypes.guess_type(path)[0] or "image/png"
				with open(path, "rb") as fh:
					data = f"data:{mime};base64,{base64.b64encode(fh.read()).decode()}"
				cache[url] = data
				return data
		except Exception:
			pass
		return get_url(url)
	if url.startswith("/"):
		return get_url(url)
	return url


def _safe_color(c):
	c = cstr(c).strip()
	return c if re.fullmatch(r"#[0-9a-fA-F]{3,8}|[a-zA-Z]{3,20}|rgba?\([\d\s.,%]+\)", c) else "inherit"
