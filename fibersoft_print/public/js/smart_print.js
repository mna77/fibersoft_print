// Smart Print: one-click printing from any form and bulk printing from lists.
(() => {
	const api = (m, a) => frappe.xcall("fibersoft_print.api." + m, a || {});
	const esc = (s) => frappe.utils.escape_html(s == null ? "" : String(s));
	const fsp = () => frappe.boot.fsp || { doctypes: [], form_button: 1, list_bulk: 1, designer: false };
	const PRINTER = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-2px"><path d="M6 9V2h12v7"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg>';

	// ---------------------------------------------------------------- form button
	$(document).on("form-refresh", (e, frm) => {
		if (!frm || !frm.doc || frm.is_new() || frm.meta.istable || frm.meta.issingle) return;
		const s = fsp();
		if (!s.form_button) return;
		if (s.doctypes.includes(frm.doctype)) {
			frm.add_custom_button(`${PRINTER} ${__("Smart Print")}`, () => open_dialog(frm.doctype, frm.doc.name, frm));
		} else if (s.designer && !frm._fsp_menu) {
			frm._fsp_menu = true;
			frm.page.add_menu_item(__("Design a print template"), () => frappe.set_route("smart-print-designer", { doctype: frm.doctype }));
		}
	});

	// ---------------------------------------------------------------- dialog
	function open_dialog(doctype, name, frm) {
		api("print_options", { doctype, name }).then((o) => {
			if (!o.templates.length) {
				return frappe.msgprint(__("No print templates for {0} yet.", [__(doctype)]) + (o.designer ? ` <a href="/app/smart-print-designer?doctype=${encodeURIComponent(doctype)}">${__("Design one now")}</a>` : ""));
			}
			const d = new frappe.ui.Dialog({ title: `${__("Print")} · ${esc(name)}`, size: "extra-large", fields: [{ fieldtype: "HTML", fieldname: "h" }] });
			const st = { template: o.selected || o.templates[0].name, copies: null, watermark: "auto" };
			const tpl = () => o.templates.find((t) => t.name === st.template) || o.templates[0];
			const $w = d.fields_dict.h.$wrapper;
			$w.html(`<div class="fsp-dlg">
				<div class="fsp-side">
					<label>${__("Template")}</label>
					<div class="fsp-tpls">${o.templates.map((t) => `<button class="fsp-tpl" data-t="${esc(t.name)}"><b>${esc(t.name)}</b><small>${esc(__(t.style || ""))} · ${esc(t.paper || "A4")}${t.is_default ? " · " + __("default") : ""}</small></button>`).join("")}</div>
					<div data-copies></div>
					<label>${__("Watermark")}</label>
					<select class="form-control input-xs" data-wm><option value="auto">${__("Automatic (by status)")}</option><option value="">${__("None")}</option><option value="__custom">${__("Custom text…")}</option></select>
					<input class="form-control input-xs fsp-hide" data-wmt placeholder="${__("e.g. COPY")}" style="margin-top:6px">
					${o.printed ? `<div class="fsp-hist">${__("Printed {0} time(s)", [o.printed])}${o.last_print ? ` · ${__("last by {0}", [esc(o.last_print.user)])}, ${frappe.datetime.comment_when(o.last_print.on)}` : ""}</div>` : `<div class="fsp-hist">${__("Not printed yet")}</div>`}
					<div class="fsp-acts">
						<button class="btn btn-primary btn-sm" data-a="print">${PRINTER} ${__("Print")}</button>
						<button class="btn btn-default btn-sm" data-a="pdf">${__("Download PDF")}</button>
						${frm ? `<button class="btn btn-default btn-sm" data-a="email">${__("Email")}</button>` : ""}
						${o.designer ? `<button class="btn btn-default btn-sm" data-a="design">${__("Edit design")}</button>` : ""}
					</div>
				</div>
				<div class="fsp-prev"><div class="fsp-loading">${__("Preparing preview…")}</div><iframe data-frame></iframe></div></div>`);
			const paint_copies = () => {
				const labels = tpl().copies;
				st.copies = labels.length ? labels.slice() : null;
				$w.find("[data-copies]").html(labels.length ? `<label>${__("Copies")}</label><div class="fsp-copies">${labels.map((l, i) => `<label class="fsp-cp"><input type="checkbox" data-cp="${i}" checked> ${esc(__(l))}</label>`).join("")}</div>` : "");
				$w.find("[data-cp]").on("change", () => {
					st.copies = labels.filter((l, i) => $w.find(`[data-cp="${i}"]`).prop("checked"));
					if (!st.copies.length) { $w.find("[data-cp]").first().prop("checked", true); st.copies = [labels[0]]; }
					load();
				});
			};
			let html = "";
			const load = () => {
				$w.find(".fsp-loading").show();
				api("print_html", { doctype, name, template: st.template, copies: st.copies ? JSON.stringify(st.copies) : null, watermark: st.watermark }).then((h) => {
					html = h;
					const f = $w.find("[data-frame]")[0];
					f.onload = () => {
						try {
							const doc = f.contentDocument, paper = doc.querySelector(".fsp-paper");
							if (!paper) return;
							const z = Math.min(1, (f.clientWidth - 24) / paper.offsetWidth);
							doc.body.style.zoom = z;
						} catch (e) { /* ignore */ }
					};
					f.srcdoc = h;
					$w.find(".fsp-loading").hide();
				}).catch(() => $w.find(".fsp-loading").text(__("Could not load preview")));
			};
			const mark = () => $w.find("[data-t]").removeClass("on").filter((i, el) => el.dataset.t === st.template).addClass("on");
			$w.find("[data-t]").on("click", (e) => { st.template = e.currentTarget.dataset.t; mark(); paint_copies(); load(); });
			$w.find("[data-wm]").on("change", (e) => {
				const v = e.target.value;
				$w.find("[data-wmt]").toggleClass("fsp-hide", v !== "__custom");
				if (v !== "__custom") { st.watermark = v; load(); }
			});
			$w.find("[data-wmt]").on("change", (e) => { st.watermark = e.target.value; load(); });
			$w.find('[data-a="print"]').on("click", () => {
				const f = $w.find("[data-frame]")[0];
				if (!html) return;
				api("log_print_action", { doctype, name, template: st.template, action: "Print", copies: (st.copies || [1]).length });
				const body = f.contentDocument.body, z = body.style.zoom;
				body.style.zoom = 1;
				f.contentWindow.focus();
				f.contentWindow.print();
				setTimeout(() => (body.style.zoom = z), 500);
			});
			$w.find('[data-a="pdf"]').on("click", () => {
				const q = new URLSearchParams({ doctype, name, template: st.template, watermark: st.watermark });
				if (st.copies) q.set("copies", JSON.stringify(st.copies));
				window.open("/api/method/fibersoft_print.api.download_pdf?" + q.toString(), "_blank");
			});
			$w.find('[data-a="email"]').on("click", () => {
				d.hide();
				const c = new frappe.views.CommunicationComposer({ doc: frm.doc, frm, subject: `${__(frm.meta.name)}: ${frm.doc.name}`, recipients: frm.doc.email || frm.doc.email_id || frm.doc.contact_email, attach_document_print: true });
				const pf = tpl().print_format;
				setTimeout(() => { if (pf && c.dialog && c.dialog.fields_dict.select_print_format) c.dialog.fields_dict.select_print_format.set_value(pf); }, 400);
			});
			$w.find('[data-a="design"]').on("click", () => { d.hide(); frappe.set_route("smart-print-designer", { template: st.template }); });
			mark();
			paint_copies();
			d.show();
			load();
		});
	}
	frappe.fibersoft_print = { open: open_dialog };

	// ---------------------------------------------------------------- list bulk print
	function bulk(listview) {
		const names = listview.get_checked_items(true);
		if (!names.length) return frappe.show_alert({ message: __("Select documents first"), indicator: "orange" });
		api("print_options", { doctype: listview.doctype }).then((o) => {
			if (!o.templates.length) return frappe.msgprint(__("No print templates for {0} yet.", [__(listview.doctype)]));
			const d = new frappe.ui.Dialog({
				title: __("Print {0} documents", [names.length]),
				fields: [
					{ fieldname: "template", fieldtype: "Select", label: __("Template"), options: o.templates.map((t) => t.name), default: o.selected || o.templates[0].name, reqd: 1 },
					{ fieldname: "watermark", fieldtype: "Select", label: __("Watermark"), options: [{ value: "auto", label: __("Automatic (by status)") }, { value: "", label: __("None") }], default: "auto" },
					{ fieldtype: "HTML", options: `<div class="text-muted small">${__("All selected documents are combined into one PDF, each starting on a new page.")}</div>` },
				],
				primary_action_label: __("Download PDF"),
				primary_action: (v) => {
					const form = $('<form method="POST" target="_blank" style="display:none"></form>').attr("action", "/api/method/fibersoft_print.api.bulk_pdf");
					const add = (k, val) => form.append($('<input type="hidden">').attr("name", k).val(val));
					add("doctype", listview.doctype);
					add("names", JSON.stringify(names));
					add("template", v.template);
					add("watermark", v.watermark);
					add("csrf_token", frappe.csrf_token);
					form.appendTo("body").trigger("submit");
					setTimeout(() => form.remove(), 1000);
					d.hide();
				},
			});
			d.show();
		});
	}

	const patch = () => {
		const LV = frappe.views && frappe.views.ListView;
		if (!LV || LV.prototype._fsp_patched || typeof LV.prototype.get_actions_menu_items !== "function") return false;
		const orig = LV.prototype.get_actions_menu_items;
		LV.prototype.get_actions_menu_items = function () {
			const items = orig.apply(this, arguments);
			const s = fsp();
			if (s.list_bulk && s.doctypes.includes(this.doctype)) items.push({ label: __("Smart Print"), action: () => bulk(this), standard: true });
			return items;
		};
		LV.prototype._fsp_patched = true;
		return true;
	};
	if (!patch()) $(document).on("app_ready startup", patch), setTimeout(patch, 1500);
})();
