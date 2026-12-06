"""Endpoints for the designer, the print dialog and bulk printing."""

import json

import frappe
from frappe import _
from frappe.utils import cint, cstr

from fibersoft_print import autodesign, renderer
from fibersoft_print.blocks import DEFAULT_THEME, FONTS, PAPER_MM, STYLE_KEYS, STYLES, catalog

DESIGNER_ROLES = ("Print Designer", "System Manager")
SKIP_TYPES = ("Section Break", "Column Break", "Tab Break", "HTML", "Button", "Fold", "Heading", "Table", "Table MultiSelect")


def is_designer():
	return frappe.session.user == "Administrator" or bool(set(DESIGNER_ROLES) & set(frappe.get_roles()))


def _designer():
	if not is_designer():
		frappe.throw(_("Only a Print Designer can change print templates."), frappe.PermissionError)


def _j(v, default=None):
	if v is None or v == "":
		return default
	return json.loads(v) if isinstance(v, str) else v


# ------------------------------------------------------------------ designer
@frappe.whitelist()
def designer_boot():
	_designer()
	return {
		"catalog": catalog(), "styles": list(STYLES), "presets": STYLES, "default_theme": DEFAULT_THEME, "fonts": list(FONTS), "papers": list(PAPER_MM) + ["Custom"], "style_keys": STYLE_KEYS,
		"templates": frappe.get_all("Smart Print Template", fields=["name", "document_type", "is_default", "enabled", "style", "modified"], order_by="document_type asc, modified desc"),
		"popular": [d for d in ("Sales Invoice", "Sales Order", "Quotation", "Delivery Note", "Purchase Order", "Purchase Invoice", "Purchase Receipt",
			"Payment Entry", "Stock Entry", "Material Request", "Journal Entry", "Salary Slip", "Work Order") if frappe.db.exists("DocType", d)],
	}


def _fields(meta):
	out = []
	for d in meta.fields:
		if d.fieldtype in SKIP_TYPES or not d.fieldname:
			continue
		out.append({"fieldname": d.fieldname, "label": _(d.label or d.fieldname), "fieldtype": d.fieldtype, "options": d.options if d.fieldtype == "Link" else None})
	out += [{"fieldname": f, "label": _(l), "fieldtype": t} for f, l, t in (("name", "Number", "Data"), ("owner", "Created By", "Link"), ("creation", "Created On", "Datetime"), ("modified", "Last Updated", "Datetime"))]
	return out


@frappe.whitelist()
def doctype_meta(doctype):
	_designer()
	meta = frappe.get_meta(doctype)
	tables = []
	for d in meta.get_table_fields():
		cm = frappe.get_meta(d.options)
		tables.append({"fieldname": d.fieldname, "label": _(d.label or d.fieldname), "options": d.options, "fields": _fields(cm)})
	return {"doctype": doctype, "label": _(doctype), "fields": _fields(meta), "tables": tables, "submittable": meta.is_submittable}


@frappe.whitelist()
def sample_docs(doctype, txt=None):
	filters = {"name": ["like", f"%{txt}%"]} if txt else {}
	return frappe.get_list(doctype, filters=filters, fields=["name", "modified"], order_by="modified desc", limit_page_length=20)


@frappe.whitelist(methods=["POST"])
def preview(template, docname=None, design=1):
	_designer()
	t = renderer.template_dict(_j(template))
	if not t.document_type:
		frappe.throw(_("Choose a document type"))
	doc = _sample(t.document_type, docname)
	html = renderer.render(t, doc, design=cint(design), standalone=False, copies=[None] if cint(design) else None)
	w, h = renderer.page_size(t)
	return {"html": html, "doc": doc.name if not doc.get("__islocal") else None, "width": w, "height": h,
		"margins": [t.margin_top, t.margin_right, t.margin_bottom, t.margin_left]}


def _sample(doctype, docname=None):
	if docname and frappe.db.exists(doctype, docname):
		doc = frappe.get_doc(doctype, docname)
		doc.check_permission("read")
		return doc
	name = frappe.get_list(doctype, fields=["name"], order_by="modified desc", limit_page_length=1, pluck="name")
	if name:
		return frappe.get_doc(doctype, name[0])
	doc = frappe.new_doc(doctype)
	doc.name = _("NEW-0001")
	return doc


@frappe.whitelist(methods=["POST"])
def auto_design(doctype, style="Modern"):
	_designer()
	layout, theme, page = autodesign.design(doctype, style)
	return {"layout": layout, "theme": theme, "page": page, "style": style}


@frappe.whitelist(methods=["POST"])
def save_template(data):
	_designer()
	data = _j(data, {})
	name = data.get("name")
	doc = frappe.get_doc("Smart Print Template", name) if name and frappe.db.exists("Smart Print Template", name) else frappe.new_doc("Smart Print Template")
	for f in ("template_name", "document_type", "enabled", "is_default", "style", "sample_doc", "description", "paper_size", "orientation", "page_width", "page_height",
		"margin_top", "margin_bottom", "margin_left", "margin_right", "copies", "watermark_mode", "watermark_text", "show_page_numbers", "footer_text",
		"reprint_label", "sync_print_format", "rule_field", "rule_value", "priority"):
		if f in data:
			doc.set(f, data[f])
	if "layout" in data:
		doc.layout_json = json.dumps(data["layout"], separators=(",", ":"))
	if "theme" in data:
		doc.theme_json = json.dumps(data["theme"], separators=(",", ":"))
	new_name = doc.template_name
	if not doc.is_new() and new_name and new_name != doc.name:
		doc.template_name = doc.name
		doc.save()
		frappe.rename_doc("Smart Print Template", doc.name, new_name, force=True)
		doc = frappe.get_doc("Smart Print Template", new_name)
		doc.template_name = new_name
		doc.save()
	else:
		doc.save()
	return template_data(doc.name)


@frappe.whitelist()
def template_data(name):
	doc = frappe.get_doc("Smart Print Template", name)
	d = doc.as_dict()
	d["layout"] = renderer._json(doc.layout_json, [])
	d["theme"] = renderer._json(doc.theme_json, {})
	d.pop("layout_json", None)
	d.pop("theme_json", None)
	return d


@frappe.whitelist(methods=["POST"])
def duplicate_template(name, new_name):
	_designer()
	src = frappe.get_doc("Smart Print Template", name)
	doc = frappe.copy_doc(src)
	doc.template_name = new_name
	doc.is_default = 0
	doc.print_format = None
	doc.print_count = 0
	doc.insert()
	return doc.name


@frappe.whitelist(methods=["POST"])
def delete_template(name):
	_designer()
	frappe.delete_doc("Smart Print Template", name)
	return True


# ------------------------------------------------------------------ printing
def templates_for(doctype):
	return frappe.get_all("Smart Print Template", filters={"document_type": doctype, "enabled": 1},
		fields=["name", "is_default", "style", "paper_size", "copies", "rule_field", "rule_value", "priority", "watermark_mode"], order_by="priority desc, is_default desc, modified desc")


def resolve(doc, templates=None):
	"""Best template for this document: matching rule > default > first."""
	templates = templates if templates is not None else templates_for(doc.doctype)
	for t in templates:
		if t.rule_field and cstr(doc.get(t.rule_field)) == cstr(t.rule_value):
			return t.name
	for t in templates:
		if t.is_default and not t.rule_field:
			return t.name
	plain = [t for t in templates if not t.rule_field]
	return (plain or templates or [frappe._dict(name=None)])[0].name


def _doc(doctype, name):
	doc = frappe.get_doc(doctype, name)
	if not frappe.has_permission(doctype, "print", doc) and not frappe.has_permission(doctype, "read", doc):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	doc.check_permission("read")
	return doc


def _check_template(template, doctype):
	if not frappe.db.get_value("Smart Print Template", {"name": template, "document_type": doctype}):
		frappe.throw(_("Template {0} is not for {1}").format(template, _(doctype)))


@frappe.whitelist()
def print_options(doctype, name=None):
	ts = templates_for(doctype)
	pfs = dict(frappe.get_all("Smart Print Template", filters={"document_type": doctype}, fields=["name", "print_format"], as_list=True))
	out = {"templates": [{"name": t.name, "style": t.style, "paper": t.paper_size, "print_format": pfs.get(t.name), "copies": [c.strip() for c in cstr(t.copies).splitlines() if c.strip()],
		"is_default": t.is_default} for t in ts], "designer": is_designer(), "printed": 0, "last_print": None}
	if name:
		doc = _doc(doctype, name)
		out["selected"] = resolve(doc, ts)
		log = frappe.get_all("Smart Print Log", filters={"reference_doctype": doctype, "reference_name": name}, fields=["owner", "creation"], order_by="creation desc", limit=1)
		out["printed"] = frappe.db.count("Smart Print Log", {"reference_doctype": doctype, "reference_name": name})
		if log:
			out["last_print"] = {"user": frappe.utils.get_fullname(log[0].owner), "on": str(log[0].creation)}
	elif ts:
		out["selected"] = resolve(frappe.new_doc(doctype), ts)
	return out


def _render_opts(doc, template, copies=None, watermark=None):
	copies = _j(copies)
	if isinstance(copies, list):
		copies = [c for c in copies if c] or [None]
	reprint = frappe.db.exists("Smart Print Log", {"reference_doctype": doc.doctype, "reference_name": doc.name})
	wm = "auto" if watermark in (None, "auto") else watermark
	return {"copies": copies, "watermark": wm, "reprint": bool(reprint)}


@frappe.whitelist()
def print_html(doctype, name, template=None, copies=None, watermark=None, log=0):
	doc = _doc(doctype, name)
	template = template or resolve(doc)
	if not template:
		frappe.throw(_("No print template for {0}. Create one in the Print Designer.").format(_(doctype)))
	_check_template(template, doctype)
	html = renderer.render(template, doc, web_fonts=True, browser=True, **_render_opts(doc, template, copies, watermark))
	if cint(log):
		log_print(doc, template, "Print", len(_j(copies) or [1]))
	return html


@frappe.whitelist()
def log_print_action(doctype, name, template, action="Print", copies=1):
	doc = _doc(doctype, name)
	log_print(doc, template, action, cint(copies) or 1)
	return True


def log_print(doc, template, action, copies=1):
	if not cint(frappe.db.get_single_value("Smart Print Settings", "track_prints") if frappe.db.exists("DocType", "Smart Print Settings") else 1):
		return
	frappe.get_doc({"doctype": "Smart Print Log", "reference_doctype": doc.doctype, "reference_name": doc.name, "template": template, "action": action,
		"copies": copies, "user": frappe.session.user}).insert(ignore_permissions=True)
	frappe.db.sql("update `tabSmart Print Template` set print_count = coalesce(print_count,0) + 1 where name=%s", template)
	frappe.db.commit()


def _pdf(html, t, filename):
	from frappe.utils.pdf import get_pdf

	frappe.local.response.filename = filename
	frappe.local.response.filecontent = get_pdf(html, renderer.pdf_options(renderer.template_dict(t)))
	frappe.local.response.type = "pdf"


@frappe.whitelist()
def download_pdf(doctype, name, template=None, copies=None, watermark=None):
	doc = _doc(doctype, name)
	template = template or resolve(doc)
	_check_template(template, doctype)
	opts = _render_opts(doc, template, copies, watermark)
	html = renderer.render(template, doc, **opts)
	log_print(doc, template, "PDF", len(opts["copies"] or [1]))
	_pdf(html, template, f"{doc.name.replace('/', '-')}.pdf")


@frappe.whitelist()
def bulk_pdf(doctype, names, template=None, watermark=None):
	names = _j(names, [])
	if not names:
		frappe.throw(_("Select documents first"))
	if len(names) > 500:
		frappe.throw(_("Please print at most 500 documents at a time."))
	docs = [_doc(doctype, n) for n in names]
	template = template or resolve(docs[0])
	_check_template(template, doctype)
	html = renderer.render_many(template, docs, watermark="auto" if watermark in (None, "auto") else watermark)
	for d in docs:
		log_print(d, template, "Bulk PDF", 1)
	_pdf(html, template, f"{frappe.scrub(doctype)}-{len(docs)}.pdf")


def boot(bootinfo):
	try:
		s = frappe.get_cached_doc("Smart Print Settings")
		bootinfo.fsp = {
			"doctypes": sorted(set(frappe.get_all("Smart Print Template", filters={"enabled": 1}, pluck="document_type"))),
			"form_button": cint(s.form_button), "list_bulk": cint(s.list_bulk), "designer": is_designer(),
		}
	except Exception:
		bootinfo.fsp = {"doctypes": [], "form_button": 1, "list_bulk": 1, "designer": False}
