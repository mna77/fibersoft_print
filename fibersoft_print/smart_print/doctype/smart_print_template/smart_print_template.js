frappe.ui.form.on("Smart Print Template", {
	refresh(frm) {
		if (!frm.is_new()) frm.add_custom_button(__("Open in Designer"), () => frappe.set_route("smart-print-designer", { template: frm.doc.name }));
		frm.set_query("document_type", () => ({ filters: { istable: 0, issingle: 0 } }));
	},
});
