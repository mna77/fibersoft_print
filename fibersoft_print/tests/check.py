"""Functional checks: bench --site <site> execute fibersoft_print.tests.check.run"""

import json
import traceback

import frappe
from frappe.utils import cint

R = []


def ok(name, cond, info=""):
	R.append((bool(cond), name, info))
	print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  -> {str(info)[:300]}"))


def run():
	frappe.set_user("Administrator")
	try:
		_run()
	except Exception:
		ok("no crash", False, traceback.format_exc())
	finally:
		frappe.db.rollback()
		for n in ("T Rule", "T Saved", "T Renamed", "T Copy"):
			if frappe.db.exists("Smart Print Template", n):
				frappe.delete_doc("Smart Print Template", n, force=1)
		frappe.db.commit()
		frappe.set_user("Administrator")
	p = sum(1 for x in R if x[0])
	print(f"\nRESULT: {p}/{len(R)} passed")
	for a, n, i in R:
		if not a:
			print("  FAILED:", n, "|", str(i)[:300])
	return {"passed": p, "total": len(R)}


def blk(t, props=None, **kw):
	from fibersoft_print.autodesign import block

	return block(t, props, **kw)


def _run():
	from fibersoft_print import api, autodesign, codes, renderer
	from fibersoft_print.blocks import catalog

	for n in ("T Rule", "T Saved", "T Renamed", "T Copy"):
		if frappe.db.exists("Smart Print Template", n):
			frappe.delete_doc("Smart Print Template", n, force=1)
	frappe.db.commit()

	section = lambda t: print(f"\n== {t}")
	section("install")
	ok("role", frappe.db.exists("Role", "Print Designer"))
	ok("page", frappe.db.exists("Page", "smart-print-designer"))
	ok("workspace", frappe.db.exists("Workspace", "Smart Print"))
	ok("settings", frappe.db.get_single_value("Smart Print Settings", "draft_text") == "DRAFT")
	ok("starter templates", frappe.db.exists("Smart Print Template", "Sales Invoice - Smart"))
	ok("print format synced", frappe.db.get_value("Print Format", "Sales Invoice - Smart", "html") == '{{ fibersoft_smart_print(doc, "Sales Invoice - Smart") }}')
	ok("jinja hook", "fibersoft_print.renderer.fibersoft_smart_print" in frappe.get_hooks("jinja")["methods"])

	sis = frappe.get_all("Sales Invoice", fields=["name", "docstatus"], order_by="creation asc")
	draft = next(x.name for x in sis if x.docstatus == 0)
	sub = next(x.name for x in sis if x.docstatus == 1)
	doc = frappe.get_doc("Sales Invoice", sub)

	section("codes")
	ok("code128 start/stop", codes.code128_modules("ABC")[0] == (True, 2) and codes.code128_modules("ABC")[-1] == (True, 2))
	ok("code128 digits use set C (shorter)", len(codes.code128_modules("12345678")) < len(codes.code128_modules("ABCDEFGH")))
	ok("barcode svg", "<svg" in codes.code128_svg(doc.name))
	ok("qr svg", "<path" in codes.qr_svg("https://fibersoft.online"))

	section("every block renders")
	all_blocks = []
	for c in catalog():
		b = blk(c["type"])
		if c["type"] == "columns":
			b["children"] = [[blk("text", {"html": "LEFT {{ doc.name }}"})], [blk("field", {"field": "customer"})]]
		if c["type"] == "fields":
			b["props"]["fields"] = [{"field": "posting_date"}, {"field": "customer.customer_group", "label": "Group"}, {"field": "po_no"}]
		if c["type"] == "table":
			b["props"].update(table="items", columns=[{"field": "item_name", "sub": "description"}, {"field": "qty"}, {"field": "rate"}, {"field": "amount"}], total_row=1)
		if c["type"] == "image":
			b["props"]["url"] = frappe.db.get_value("Company", doc.company, "company_logo") or "/assets/frappe/images/frappe-favicon.svg"
		if c["type"] == "field":
			b["props"]["field"] = "customer"
		all_blocks.append(b)
	t = {"document_type": "Sales Invoice", "style": "Modern", "layout": all_blocks, "theme": {}, "paper_size": "A4", "margin_top": 10, "margin_bottom": 12, "margin_left": 10, "margin_right": 10,
		"show_page_numbers": 1, "footer_text": "Thanks {{ doc.customer }}", "watermark_mode": "Status"}
	html = renderer.render(t, doc)
	for b in all_blocks:
		if b["type"] in ("page_break",):
			continue
		ok(f"block {b['type']}", f"fsp-{b['type']}" in html, b["type"])
	ok("company name in header", frappe.db.get_value("Company", doc.company, "company_name") in html)
	ok("party name", doc.customer_name in html)
	ok("linked field (customer.customer_group)", frappe.db.get_value("Customer", doc.customer, "customer_group") in html)
	ok("table rows + sub line", all(r.item_name in html for r in doc.items) and 'class="sub"' in html)
	ok("table totals row", "<tfoot>" in html)
	ok("totals grand", doc.get_formatted("grand_total") in html)
	ok("in words", "In words" in html)
	ok("jinja text", f"LEFT {doc.name}" in html)
	ok("footer with page numbers", 'id="footer-html"' in html and 'class="topage"' in html and f"Thanks {doc.customer}" in html)
	ok("stamp shows payment state", ("UNPAID" in html) or ("PAID" in html) or ("OVERDUE" in html))
	ok("image embedded as data", "data:image" in html or "frappe-favicon" in html)
	ok("standalone page shell", html.startswith("<!DOCTYPE html>") and 'id="header-html"' in html)

	section("conditions")
	t2 = dict(t, layout=[blk("text", {"html": "SHOWN-A"}, cond={"field": "docstatus", "op": "=", "value": "1"}),
		blk("text", {"html": "HIDDEN-B"}, cond={"field": "docstatus", "op": "=", "value": "0"}),
		blk("text", {"html": "SHOWN-C"}, cond={"field": "grand_total", "op": ">", "value": "1"}),
		blk("text", {"html": "HIDDEN-D"}, cond={"field": "po_no", "op": "not set"}),
		blk("text", {"html": "SHOWN-E"}, cond={"field": "status", "op": "in", "value": f"Paid, {doc.status}"})])
	h = renderer.render(t2, doc, standalone=False)
	ok("condition equals", "SHOWN-A" in h and "HIDDEN-B" not in h)
	ok("condition greater", "SHOWN-C" in h)
	ok("condition empty", "HIDDEN-D" not in h)
	ok("condition in list", "SHOWN-E" in h)
	hd = renderer.render(t2, doc, design=True, standalone=False)
	ok("design shows hidden faded", "HIDDEN-B" in hd and "fsp-hidden" in hd and 'data-bid="' in hd)

	section("copies & watermark")
	t3 = dict(t, layout=[blk("title")], copies="Original for Recipient\nDuplicate for Transporter\nTriplicate")
	h = renderer.render(t3, doc, standalone=False)
	ok("3 copies", h.count('class="fsp-sheet"') == 3 and "Duplicate for Transporter" in h and h.count("page-break-before:always") == 2)
	h = renderer.render(t3, doc, copies=["Original"], standalone=False)
	ok("copies override", h.count('class="fsp-sheet"') == 1)
	h = renderer.render(dict(t3, copies=""), frappe.get_doc("Sales Invoice", draft), standalone=False)
	ok("draft watermark", 'class="fsp-wm"' in h and ">DRAFT<" in h)
	h = renderer.render(dict(t3, copies=""), doc, standalone=False)
	ok("no watermark when submitted", 'class="fsp-wm"' not in h)
	h = renderer.render(dict(t3, copies="", watermark_mode="Custom", watermark_text="CONFIDENTIAL"), doc, standalone=False)
	ok("custom watermark", "CONFIDENTIAL" in h)
	h = renderer.render(dict(t3, copies="", reprint_label=1), doc, reprint=True, standalone=False)
	ok("reprint label", ">DUPLICATE<" in h)

	section("paper & pdf")
	ok("A4 portrait", renderer.page_size(frappe._dict(paper_size="A4")) == (210, 297))
	ok("landscape swaps", renderer.page_size(frappe._dict(paper_size="A5", orientation="Landscape")) == (210, 148))
	ok("thermal width", renderer.pdf_options(renderer.template_dict({"paper_size": "Thermal 80mm", "layout": []}))["page-width"] == "80mm")
	ok("custom size", renderer.page_size(frappe._dict(paper_size="Custom", page_width=100, page_height=150)) == (100, 150))
	from frappe.utils.pdf import get_pdf

	pdf = get_pdf(renderer.render("Sales Invoice - Smart", doc), renderer.pdf_options(renderer.template_dict("Sales Invoice - Smart")))
	ok("pdf generated", pdf[:4] == b"%PDF" and len(pdf) > 5000)
	from pypdf import PdfReader
	import io

	norm = lambda x: " ".join(x.split())
	txt = norm(PdfReader(io.BytesIO(pdf)).pages[0].extract_text())
	ok("pdf has page number footer", "Page 1 of 1" in txt, txt[-200:])
	ok("pdf has totals", "Grand Total" in txt or "Rounded Total" in txt)
	tt = renderer.template_dict("Sales Invoice - Smart")
	pdf3 = get_pdf(renderer.render(tt, doc, copies=["A", "B", "C"]), renderer.pdf_options(tt))
	ok("3 copies -> 3 pages", len(PdfReader(io.BytesIO(pdf3)).pages) == 3)
	many = renderer.render_many(tt, [frappe.get_doc("Sales Invoice", x.name) for x in sis])
	pdfm = get_pdf(many, renderer.pdf_options(tt))
	ok("bulk pdf one page per doc", len(PdfReader(io.BytesIO(pdfm)).pages) == len(sis), len(PdfReader(io.BytesIO(pdfm)).pages))
	long = dict(t, layout=[blk("table", {"table": "items", "columns": [{"field": "item_name"}, {"field": "qty"}]})])
	d2 = frappe.get_doc("Sales Invoice", draft)
	for _i in range(60):
		d2.append("items", {"item_name": "Extra row", "qty": 1, "rate": 1, "amount": 1})
	pdfl = get_pdf(renderer.render(long, d2), renderer.pdf_options(renderer.template_dict(long)))
	pages = PdfReader(io.BytesIO(pdfl)).pages
	ok("long table spans pages with repeated header", len(pages) >= 2 and "ITEM NAME" in pages[1].extract_text().upper(), len(pages))
	ok("page x of y on page 2", f"Page 2 of {len(pages)}" in norm(pages[1].extract_text()))

	section("standard print integration")
	sp = frappe.get_print("Sales Invoice", sub, print_format="Sales Invoice - Smart")
	ok("standard print uses design", "fsp-doc" in sp and doc.customer_name in sp)
	tdoc = frappe.get_doc("Smart Print Template", "Sales Invoice - Smart")
	tdoc.is_default = 1
	tdoc.save()
	ok("default sets print format default", frappe.get_meta("Sales Invoice", cached=False).default_print_format == tdoc.print_format)
	tdoc.enabled = 0
	tdoc.save()
	ok("disabled template disables print format", frappe.db.get_value("Print Format", tdoc.print_format, "disabled") == 1)
	tdoc.enabled = 1
	tdoc.save()

	section("auto design")
	for dt in ("Sales Invoice", "Sales Order", "Quotation", "Delivery Note", "Purchase Order", "Purchase Invoice", "Payment Entry", "Stock Entry", "Journal Entry", "Material Request", "ToDo", "Customer"):
		if not frappe.db.exists("DocType", dt):
			continue
		for style in ("Classic", "Modern", "Minimal", "Compact", "Thermal"):
			L, th, pg = autodesign.design(dt, style)
			sample = api._sample(dt)
			h = renderer.render({"document_type": dt, "style": style, "layout": L, "theme": th, **pg}, sample, design=True, standalone=False)
			if not ("fsp-doc" in h and "color:#b91c1c" not in h):
				ok(f"auto design {dt}/{style}", False, h[:300])
				break
		else:
			ok(f"auto design {dt} (5 styles)", True)
	L, th, pg = autodesign.design("Sales Invoice", "Thermal")
	ok("thermal paper", pg["paper_size"] == "Thermal 80mm" and any(b["type"] == "barcode" for b in L))

	section("template rules & api")
	frappe.get_doc({"doctype": "Smart Print Template", "template_name": "T Rule", "document_type": "Sales Invoice", "rule_field": "customer", "rule_value": doc.customer,
		"layout_json": json.dumps([blk("title")]), "sync_print_format": 0, "priority": 5}).insert()
	ok("rule template wins", api.resolve(doc) == "T Rule")
	other = frappe._dict(doctype="Sales Invoice", customer="Someone Else", get=lambda k, d=None: {"customer": "Someone Else"}.get(k, d))
	ok("default when rule not matched", api.resolve(other) == "Sales Invoice - Smart")
	opts = api.print_options("Sales Invoice", sub)
	ok("print options", opts["selected"] == "T Rule" and any(t["name"] == "Sales Invoice - Smart" for t in opts["templates"]))
	html = api.print_html("Sales Invoice", sub, "Sales Invoice - Smart", json.dumps(["Original", "Copy"]))
	ok("print_html copies", html.count('class="fsp-sheet"') == 2 and "@page" in html and "fonts.googleapis" in html)
	n0 = frappe.db.count("Smart Print Log", {"reference_name": sub})
	api.log_print_action("Sales Invoice", sub, "Sales Invoice - Smart", "Print", 2)
	ok("print log", frappe.db.count("Smart Print Log", {"reference_name": sub}) == n0 + 1)
	ok("printed counter", api.print_options("Sales Invoice", sub)["printed"] == n0 + 1)
	h = api.print_html("Sales Invoice", sub, "Sales Invoice - Smart")
	ok("wrong template refused", _raises(lambda: api.print_html("Sales Invoice", sub, "Quotation - Smart")))
	saved = api.save_template(json.dumps({"template_name": "T Saved", "document_type": "Quotation", "layout": [blk("header"), blk("title")], "theme": {"primary": "#ff0000"}, "style": "Modern"}))
	ok("save template", saved["name"] == "T Saved" and saved["layout"][0]["type"] == "header" and saved["theme"]["primary"] == "#ff0000")
	ok("synced print format created", frappe.db.exists("Print Format", saved["print_format"]))
	ren = api.save_template(json.dumps({"name": "T Saved", "template_name": "T Renamed", "layout": saved["layout"]}))
	ok("rename keeps print format working", ren["name"] == "T Renamed" and '"T Renamed"' in frappe.db.get_value("Print Format", ren["print_format"], "html"))
	dup = api.duplicate_template("T Renamed", "T Copy")
	ok("duplicate", frappe.db.get_value("Smart Print Template", dup, "document_type") == "Quotation")
	api.delete_template("T Copy")
	ok("delete removes print format", not frappe.db.exists("Smart Print Template", "T Copy"))
	m = api.doctype_meta("Sales Invoice")
	ok("doctype meta", any(t["fieldname"] == "items" for t in m["tables"]) and any(f["fieldname"] == "customer" for f in m["fields"]))
	pv = api.preview(json.dumps({"document_type": "Sales Invoice", "layout": [blk("title")], "theme": {}}), sub, 1)
	ok("preview api", "data-bid" in pv["html"] and pv["width"] == 210)
	ok("bad layout json rejected", _raises(lambda: frappe.get_doc({"doctype": "Smart Print Template", "template_name": "Bad", "document_type": "ToDo", "layout_json": "{oops"}).insert()))
	ok("child table doctype rejected", _raises(lambda: frappe.get_doc({"doctype": "Smart Print Template", "template_name": "Bad2", "document_type": "Sales Invoice Item"}).insert()))

	section("safety")
	evil = dict(t, layout=[blk("field", {"field": "remarks"})])
	d3 = frappe.get_doc("Sales Invoice", draft)
	d3.remarks = "<script>alert(1)</script>"
	d3.meta.get_field("remarks")
	h = renderer.render(evil, d3, standalone=False)
	ok("field values escaped", "<script>alert" not in h)
	h = renderer.render(dict(t, layout=[blk("text", {"html": "x"}, style={"color": "red;background:url(x)"})]), doc, standalone=False)
	ok("style values sanitised", "url(x)" not in h)


def _raises(fn):
	try:
		fn()
	except Exception:
		return True
	return False
