import frappe
from frappe.model.document import Document


class SmartPrintSettings(Document):
	def on_update(self):
		frappe.clear_cache()
