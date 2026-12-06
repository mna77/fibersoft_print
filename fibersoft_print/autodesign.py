"""One-click layouts: look at a document type and build a sensible print design."""

import uuid

import frappe
from frappe.utils import cint

from fibersoft_print.blocks import STYLES, defaults
from fibersoft_print.renderer import PARTY_FIELDS

DATE_FIELDS = ("posting_date", "transaction_date", "date", "schedule_date", "due_date", "delivery_date", "valid_till", "payment_date", "expected_delivery_date")
REF_FIELDS = ("po_no", "customer_po", "supplier_invoice_no", "bill_no", "vehicle_no", "lr_no", "transporter_name", "mode_of_payment", "reference_no", "reference_date",
	"stock_entry_type", "purpose", "material_request_type", "employee_name", "department")
TOTAL_FIELDS = ("total", "net_total", "discount_amount", "total_taxes_and_charges", "grand_total", "rounding_adjustment", "rounded_total")
ITEM_PREF = ["item_code", "item_name", "description", "qty", "uom", "rate", "discount_percentage", "amount"]
NUM = ("Currency", "Float", "Int", "Percent")


def bid():
	return uuid.uuid4().hex[:8]


def block(btype, props=None, style=None, children=None, cond=None):
	b = {"id": bid(), "type": btype, "props": {**defaults(btype), **(props or {})}, "style": style or {}}
	if children is not None:
		b["children"] = children
	if cond:
		b["cond"] = cond
	return b


def item_columns(cmeta, thermal=False):
	have = {d.fieldname: d for d in cmeta.fields}
	cols = []
	if "item_name" in have or "item_code" in have:
		main = "item_name" if "item_name" in have else "item_code"
		sub = "" if thermal else ("description" if "description" in have else ("item_code" if main == "item_name" and "item_code" in have else ""))
		cols.append({"field": main, "label": "Item", "sub": sub, "width": 0 if thermal else 40})
	wanted = ["qty", "amount"] if thermal else ["qty", "uom", "rate", "amount"]
	for f in wanted:
		if f in have:
			cols.append({"field": f})
	if len(cols) < 2:
		cols = [{"field": d.fieldname} for d in cmeta.fields if d.in_list_view and d.fieldtype not in ("Section Break", "Column Break")][:6]
	if len(cols) < 2:
		cols = [{"field": d.fieldname} for d in cmeta.fields if d.fieldtype in ("Data", "Link", "Float", "Currency", "Int", "Date", "Select")][:5]
	return cols


def pick(meta, names, limit=6):
	return [f for f in names if meta.get_field(f)][:limit]


def design(doctype, style="Modern"):
	"""-> (layout, theme, page settings)"""
	meta = frappe.get_meta(doctype)
	thermal = style == "Thermal"
	party = next((f for f in PARTY_FIELDS if meta.get_field(f)), None)
	tables = [d for d in meta.get_table_fields() if d.fieldname not in ("taxes", "sales_team", "payment_schedule", "packed_items", "pricing_rules", "advances", "timesheets", "payments")]
	main_table = next((d for d in tables if d.fieldname == "items"), tables[0] if tables else None)
	dates = pick(meta, DATE_FIELDS, 3)
	refs = pick(meta, REF_FIELDS, 4)
	totals = pick(meta, TOTAL_FIELDS, 7)

	L = []
	if thermal:
		L.append(block("header", {"layout": "center", "logo_height": 12, "show_tax_id": 1}, {"align": "center"}))
		L.append(block("title", {"size": 11}, {"align": "center"}))
		info = ([party] if party else []) + dates[:1] + refs[:1]
		if info:
			L.append(block("fields", {"fields": [{"field": f} for f in info], "columns": 1}))
	else:
		L.append(block("header", {"layout": "split"}))
		L.append(block("title", {"size": 18 if style == "Modern" else 16}))
		left = [block("party")] if party else [block("fields", {"fields": [{"field": f} for f in pick(meta, [d.fieldname for d in meta.fields if d.in_list_view or d.bold], 4)], "columns": 1})]
		right_fields = [{"field": f} for f in dates[1:] + refs]
		right = [block("fields", {"fields": right_fields, "columns": 1})] if right_fields else []
		if right:
			L.append(block("columns", {"ratio": "3:2"}, children=[left, right]))
		else:
			L.extend(left)

	if main_table:
		cmeta = frappe.get_meta(main_table.options)
		L.append(block("table", {"table": main_table.fieldname, "columns": item_columns(cmeta, thermal), "sr": 0 if thermal else 1,
			"total_row": 1 if cmeta.get_field("qty") and not thermal else 0}))
	if meta.get_field("taxes") and not thermal:
		tm = frappe.get_meta(meta.get_field("taxes").options)
		tcols = [{"field": f} for f in ("description", "rate", "tax_amount") if tm.get_field(f)]
		if tcols:
			L.append(block("table", {"table": "taxes", "columns": tcols, "sr": 0, "table_style": "minimal"}, cond={"field": "total_taxes_and_charges", "op": "set"}))

	if totals:
		tot = block("totals", {"width": 100 if thermal else 100, "in_words": 0 if thermal else 1})
		if thermal:
			L.append(tot)
		else:
			notes = []
			if meta.get_field("terms"):
				notes.append(block("terms"))
			notes.append(block("qr", {"size": 22, "caption": "Scan to view online"}))
			L.append(block("columns", {"ratio": "1:1"}, children=[notes, [tot]]))
	elif meta.get_field("terms"):
		L.append(block("terms"))

	if thermal:
		L.append(block("divider", {"line": "dashed"}))
		L.append(block("barcode", {"height": 10}, {"align": "center"}))
		L.append(block("text", {"html": "<div style='text-align:center'>Thank you for your business!</div>"}))
	else:
		labels = ["Prepared by", "Approved by", "Received by"]
		L.append(block("signature", {"labels": labels}))

	theme = dict(STYLES.get(style, STYLES["Modern"]))
	page = {"paper_size": "Thermal 80mm" if thermal else "A4", "orientation": "Portrait",
		"margin_top": 4 if thermal else 10, "margin_bottom": 6 if thermal else 14, "margin_left": 3 if thermal else 10, "margin_right": 3 if thermal else 10,
		"show_page_numbers": 0 if thermal else 1, "watermark_mode": "Status"}
	return L, theme, page
