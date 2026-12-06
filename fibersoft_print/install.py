import frappe


def after_install():
	ensure_role()
	s = frappe.get_single("Smart Print Settings")
	for k, v in {"form_button": 1, "list_bulk": 1, "track_prints": 1, "default_paper": "A4", "default_style": "Modern", "draft_text": "DRAFT",
		"cancelled_text": "CANCELLED", "paid_text": "PAID", "duplicate_text": "DUPLICATE", "watermark_opacity": 8}.items():
		if s.get(k) in (None, ""):
			s.set(k, v)
	s.flags.ignore_permissions = True
	s.save()
	starter_templates()
	frappe.db.commit()


def after_migrate():
	ensure_role()


def ensure_role():
	if not frappe.db.exists("Role", "Print Designer"):
		frappe.get_doc({"doctype": "Role", "role_name": "Print Designer", "desk_access": 1}).insert(ignore_permissions=True)


def starter_templates():
	"""Ready-made designs for the most used documents (only if those document types exist)."""
	import json

	from fibersoft_print.autodesign import design

	for dt, style in (("Sales Invoice", "Modern"), ("Quotation", "Modern"), ("Sales Order", "Classic"), ("Delivery Note", "Compact"), ("Purchase Order", "Classic")):
		name = f"{dt} - Smart"
		if not frappe.db.exists("DocType", dt) or frappe.db.exists("Smart Print Template", name):
			continue
		try:
			layout, theme, page = design(dt, style)
			doc = frappe.get_doc({"doctype": "Smart Print Template", "template_name": name, "document_type": dt, "style": style, "enabled": 1,
				"is_default": 0, "layout_json": json.dumps(layout), "theme_json": json.dumps(theme), "sync_print_format": 1, **page})
			if dt in ("Sales Invoice", "Delivery Note"):
				doc.copies = "Original for Recipient\nDuplicate for Transporter" if dt == "Delivery Note" else ""
			doc.insert(ignore_permissions=True)
		except Exception:
			frappe.log_error(title=f"Smart print starter {dt}")


def before_uninstall():
	for pf in frappe.get_all("Print Format", filters={"html": ["like", "%fibersoft_smart_print%"]}, pluck="name"):
		for ps in frappe.get_all("Property Setter", filters={"property": "default_print_format", "value": pf}, pluck="name"):
			frappe.delete_doc("Property Setter", ps, ignore_permissions=True)
		frappe.delete_doc("Print Format", pf, ignore_permissions=True, force=True)
