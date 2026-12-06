import json

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint


class SmartPrintTemplate(Document):
	def validate(self):
		for f in ("layout_json", "theme_json"):
			v = self.get(f)
			if v:
				try:
					json.loads(v)
				except ValueError:
					frappe.throw(_("{0} is not valid").format(self.meta.get_label(f)))
		if not self.layout_json:
			self.layout_json = "[]"
		if not frappe.db.exists("DocType", self.document_type):
			frappe.throw(_("Unknown document type {0}").format(self.document_type))
		if frappe.get_meta(self.document_type).istable:
			frappe.throw(_("Choose a main document type, not a table"))
		if self.rule_field and not frappe.get_meta(self.document_type).get_field(self.rule_field):
			frappe.throw(_("{0} has no field {1}").format(self.document_type, self.rule_field))

	def on_update(self):
		if cint(self.is_default) and not self.rule_field:
			frappe.db.sql("""update `tabSmart Print Template` set is_default=0 where document_type=%s and name!=%s and coalesce(rule_field,'')=''""", (self.document_type, self.name))
		self.sync()
		frappe.clear_cache(doctype=self.document_type)

	def sync(self):
		"""Keep a real Print Format so email, PDF and the standard print menu use this design."""
		if not cint(self.sync_print_format):
			if self.print_format and frappe.db.exists("Print Format", self.print_format):
				frappe.db.set_value("Print Format", self.print_format, "disabled", 1)
			return
		name = self.print_format or self.template_name
		if not self.print_format and frappe.db.exists("Print Format", name):
			other = frappe.db.get_value("Print Format", name, ["doc_type", "html"], as_dict=True)
			if "fibersoft_smart_print" not in (other.html or ""):
				name = f"{self.template_name} (Smart)"
		pf = frappe.get_doc("Print Format", name) if frappe.db.exists("Print Format", name) else frappe.new_doc("Print Format")
		if pf.is_new():
			pf.name = name
			pf.__newname = name
		safe = self.name.replace("\\", "\\\\").replace('"', '\\"')
		pf.update({
			"doc_type": self.document_type, "module": "Smart Print", "standard": "No", "custom_format": 1, "print_format_type": "Jinja",
			"html": '{{ fibersoft_smart_print(doc, "%s") }}' % safe, "disabled": 0 if cint(self.enabled) else 1,
			"margin_top": self.margin_top or 0, "margin_bottom": max(self.margin_bottom or 0, 12 if self.show_page_numbers else 0),
			"margin_left": self.margin_left or 0, "margin_right": self.margin_right or 0, "page_number": "Hide", "print_format_builder": 0,
			"line_breaks": 0, "absolute_value": 0,
		})
		pf.flags.ignore_permissions = True
		if pf.is_new():
			pf.insert(set_name=name)
		else:
			pf.save()
		if self.print_format != pf.name:
			self.db_set("print_format", pf.name, update_modified=False)
		if cint(self.is_default) and cint(self.enabled) and not self.rule_field:
			from frappe.custom.doctype.property_setter.property_setter import make_property_setter

			make_property_setter(self.document_type, None, "default_print_format", pf.name, "Data", for_doctype=True, validate_fields_for_doctype=False)

	def on_trash(self):
		if self.print_format and frappe.db.exists("Print Format", self.print_format):
			ps = frappe.db.get_value("Property Setter", {"doc_type": self.document_type, "property": "default_print_format", "value": self.print_format})
			if ps:
				frappe.delete_doc("Property Setter", ps, ignore_permissions=True)
			frappe.delete_doc("Print Format", self.print_format, ignore_permissions=True, force=True)
