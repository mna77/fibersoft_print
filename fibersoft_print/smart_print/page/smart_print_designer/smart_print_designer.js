// Print Designer — drag & drop print templates.
frappe.pages["smart-print-designer"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Print Designer"), single_column: true });
	$(wrapper).addClass("fpd-page");
	wrapper.fpd = new PrintDesigner(page, wrapper);
};
frappe.pages["smart-print-designer"].on_page_show = function (wrapper) {
	wrapper.fpd && wrapper.fpd.on_show();
};

const FPD_I = {
	printer: '<path d="M6 9V2h12v7"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/>',
	columns: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M12 3v18"/>', minus: '<path d="M5 12h14"/>', space: '<path d="M12 5v14M8 9l4-4 4 4M8 15l4 4 4-4"/>',
	break: '<path d="M4 4h16v6H4zM4 14h16v6H4z" stroke-dasharray="2 2"/>', building: '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01"/>',
	heading: '<path d="M6 4v16M18 4v16M6 12h12"/>', user: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
	grid: '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>',
	field: '<rect x="3" y="7" width="18" height="10" rx="2"/><path d="M7 12h6"/>', table: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18"/>',
	sum: '<path d="M18 7V4H6l6 8-6 8h12v-3"/>', doc: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8"/>',
	text: '<path d="M4 7V4h16v3M9 20h6M12 4v16"/>', bank: '<path d="M3 21h18M3 10h18M5 6l7-3 7 3M4 10v11M20 10v11M8 14v3M12 14v3M16 14v3"/>',
	image: '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/>',
	qr: '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><path d="M14 14h3v3h-3zM20 14v.01M14 20h.01M17 17h4v4"/>',
	barcode: '<path d="M3 5v14M7 5v14M10 5v14M14 5v14M17 5v14M21 5v14"/>', sign: '<path d="M3 17c3-4 5-9 7-9s-1 9 2 9 3-5 5-5 2 3 4 3"/><path d="M3 21h18"/>',
	stamp: '<path d="M5 22h14M5 18h14v-3a3 3 0 0 0-3-3h-1V8a3 3 0 1 0-6 0v4H8a3 3 0 0 0-3 3z"/>', code: '<path d="M16 18l6-6-6-6M8 6l-6 6 6 6"/>',
	undo: '<path d="M3 7v6h6"/><path d="M21 17a9 9 0 0 0-15-6.7L3 13"/>', redo: '<path d="M21 7v6h-6"/><path d="M3 17a9 9 0 0 1 15-6.7L21 13"/>',
	save: '<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><path d="M17 21v-8H7v8M7 3v5h8"/>',
	pdf: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M12 18v-6M9 15l3 3 3-3"/>',
	trash: '<path d="M3 6h18M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6M10 11v6M14 11v6M9 6V4h6v2"/>', copy: '<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
	up: '<path d="M18 15l-6-6-6 6"/>', down: '<path d="M6 9l6 6 6-6"/>', plus: '<path d="M12 5v14M5 12h14"/>', x: '<path d="M18 6L6 18M6 6l12 12"/>',
	layers: '<path d="M12 2l10 5-10 5L2 7z"/><path d="M2 17l10 5 10-5M2 12l10 5 10-5"/>', page: '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M9 6h6"/>',
	palette: '<circle cx="13.5" cy="6.5" r="1"/><circle cx="17.5" cy="10.5" r="1"/><circle cx="8.5" cy="7.5" r="1"/><circle cx="6.5" cy="12.5" r="1"/><path d="M12 2a10 10 0 0 0 0 20c1 0 2-.8 2-2 0-.5-.2-1-.5-1.3-.3-.4-.5-.8-.5-1.3 0-1.1.9-2 2-2h2.3A5.6 5.6 0 0 0 22 10c0-4.4-4.5-8-10-8z"/>',
	blocks: '<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>',
	spark: '<path d="M12 3l1.8 4.6L18 9.4l-4.2 1.8L12 16l-1.8-4.8L6 9.4l4.2-1.8z"/>', drag: '<circle cx="9" cy="6" r="1"/><circle cx="15" cy="6" r="1"/><circle cx="9" cy="12" r="1"/><circle cx="15" cy="12" r="1"/><circle cx="9" cy="18" r="1"/><circle cx="15" cy="18" r="1"/>',
	car: '<path d="M6 9l6 6 6-6"/>', cursor: '<path d="M3 3l7 18 2.5-7.5L20 11z"/>', eye: '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/>',
	more: '<circle cx="12" cy="5" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="12" cy="19" r="1"/>', star: '<path d="M12 2l3 7 7 .6-5.3 4.6 1.6 7.1L12 17.8 5.7 21.3l1.6-7.1L2 9.6 9 9z"/>',
};
const fpdI = (n, c = "i") => `<svg class="${c}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${FPD_I[n] || FPD_I.field}</svg>`;
const fpdEsc = (s) => frappe.utils.escape_html(s == null ? "" : String(s));
const fpdApi = (m, args, opts) => frappe.xcall("fibersoft_print.api." + m, args || {}, opts);
const fpdClone = (o) => JSON.parse(JSON.stringify(o));
const fpdId = () => Math.random().toString(36).slice(2, 10);
const FPD_PAGE_KEYS = ["template_name", "document_type", "enabled", "is_default", "style", "sample_doc", "description", "paper_size", "orientation", "page_width", "page_height",
	"margin_top", "margin_bottom", "margin_left", "margin_right", "copies", "watermark_mode", "watermark_text", "show_page_numbers", "footer_text", "reprint_label",
	"sync_print_format", "rule_field", "rule_value", "priority"];
const FPD_STYLE_PREVIEW = { Classic: ["#111827", "#f3f4f6"], Modern: ["#1d4ed8", "#1d4ed8"], Minimal: ["#111827", "#ffffff"], Compact: ["#0f766e", "#ecfdf5"], Thermal: ["#000000", "#ffffff"] };

class PrintDesigner {
	constructor(page, wrapper) {
		this.page = page;
		this.wrapper = wrapper;
		this.zoom = 1;
		this.hist = [];
		this.future = [];
		this.dirty = false;
		this.metas = {};
		this.$root = $('<div class="fpd"></div>').appendTo(page.main);
		this.$root.html(`<div class="fpd-card"><div class="mu">${__("Loading…")}</div></div>`);
		$(window).on("beforeunload.fpd", () => (this.dirty ? __("You have unsaved changes") : undefined));
		$(document).on("keydown.fpd", (e) => this.keys(e));
		fpdApi("designer_boot").then((b) => {
			this.boot = b;
			this.cat = {};
			b.catalog.forEach((c) => (this.cat[c.type] = c));
			this.ready = true;
			this.on_show();
		});
	}

	on_show() {
		if (!this.ready) return;
		const ro = frappe.route_options || {};
		frappe.route_options = null;
		if (ro.template) return this.open(ro.template);
		if (ro.doctype) return this.welcome(ro.doctype);
		if (!this.t) this.welcome();
	}

	// ------------------------------------------------------------ welcome / open
	welcome(doctype) {
		if (this.dirty && !confirm(__("Discard unsaved changes?"))) return;
		this.t = null;
		this.dirty = false;
		const tpls = this.boot.templates;
		const byDt = {};
		tpls.forEach((t) => (byDt[t.document_type] = byDt[t.document_type] || []).push(t));
		this.$root.html(`<div class="fpd-welcome">
			<div class="fpd-hero"><div class="fpd-top" style="all:unset"><span class="logo" style="width:48px;height:48px;border-radius:14px;background:linear-gradient(135deg,#2563eb,#7c3aed);color:#fff;display:inline-flex;align-items:center;justify-content:center">${fpdI("printer", "i").replace('class="i"', 'style="width:24px;height:24px"')}</span></div>
				<div class="grow"><h3>${__("Print Designer")}</h3><p>${__("Design beautiful invoices, quotations, delivery notes and any other document. Drag blocks onto the page, see your real data live, and print with one click.")}</p></div></div>
			<div class="fpd-card"><h4><span class="ic">${fpdI("spark")}</span>${__("Create a new design")}</h4>
				<div class="fpd-grid2" style="grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px">
					<div><label class="lb">${__("1. Document type")}</label><div data-dt></div>
						<div class="fpd-chips" style="margin-top:6px">${this.boot.popular.map((d) => `<span class="fpd-chip" data-pop="${fpdEsc(d)}">${fpdEsc(__(d))}</span>`).join("")}</div></div>
					<div><label class="lb">${__("2. Starting style")}</label><div class="fpd-styles" style="grid-template-columns:repeat(3,minmax(0,1fr))">${this.boot.styles.map((s) => this.style_card(s, s === "Modern")).join("")}
						<div class="fpd-style" data-style="Blank"><div class="sw" style="align-items:center;justify-content:center;color:#94a3b8">${fpdI("plus")}</div><b>${__("Blank")}</b></div></div></div>
				</div>
				<div class="row2" style="justify-content:flex-end"><span class="mu">${__("A complete layout is built for you automatically — then adjust anything.")}</span><button class="fpd-btn pri" data-act="create">${fpdI("spark")}${__("Create design")}</button></div>
			</div>
			<div class="fpd-card"><h4><span class="ic">${fpdI("doc")}</span>${__("Your templates")} <span class="mu" style="font-weight:500">(${tpls.length})</span></h4>
				${tpls.length ? Object.keys(byDt).sort().map((dt) => `<div class="fpd-grp">${fpdEsc(__(dt))}</div><div class="fpd-tpls" style="margin-bottom:8px">${byDt[dt].map((t) => `<div class="fpd-tpl" data-open="${fpdEsc(t.name)}" style="--pc:${(FPD_STYLE_PREVIEW[t.style] || ["#2563eb"])[0]}"><span class="ic"></span><div class="grow"><b>${fpdEsc(t.name)}</b><small>${fpdEsc(__(t.style || "Custom"))} · ${frappe.datetime.comment_when(t.modified)}</small></div>${t.is_default ? `<span class="fpd-badge">${__("Default")}</span>` : ""}${t.enabled ? "" : `<span class="fpd-badge" style="background:#f1f5f9;color:#64748b">${__("Off")}</span>`}</div>`).join("")}</div>`).join("")
					: `<div class="mu">${__("No templates yet. Create your first design above.")}</div>`}
			</div></div>`);
		const $w = this.$root;
		this.dt_ctrl = frappe.ui.form.make_control({ parent: $w.find("[data-dt]"), df: { fieldtype: "Link", options: "DocType", fieldname: "dt", placeholder: __("e.g. Sales Invoice"),
			get_query: () => ({ filters: { istable: 0, issingle: 0 } }) }, render_input: true });
		if (doctype) this.dt_ctrl.set_value(doctype);
		$w.find("[data-pop]").on("click", (e) => { this.dt_ctrl.set_value($(e.currentTarget).data("pop")); $w.find("[data-pop]").removeClass("on"); $(e.currentTarget).addClass("on"); });
		$w.find("[data-style]").on("click", (e) => { $w.find("[data-style]").removeClass("on"); $(e.currentTarget).addClass("on"); });
		$w.find("[data-open]").on("click", (e) => this.open($(e.currentTarget).data("open")));
		$w.find('[data-act="create"]').on("click", () => {
			const dt = this.dt_ctrl.get_value();
			if (!dt) return frappe.show_alert({ message: __("Choose a document type"), indicator: "orange" });
			this.create(dt, $w.find(".fpd-style.on").data("style") || "Modern");
		});
	}

	style_card(s, on) {
		const [p, h] = FPD_STYLE_PREVIEW[s] || ["#2563eb", "#eef2ff"];
		return `<div class="fpd-style ${on ? "on" : ""}" data-style="${s}"><div class="sw"><i style="background:${p};width:55%"></i><i style="background:${h};border:1px solid #e5e7eb;height:6px"></i><i style="background:#e5e7eb;width:80%"></i></div><b>${__(s)}</b></div>`;
	}

	create(doctype, style) {
		const base = { template_name: `${doctype} - ${__(style === "Blank" ? "Custom" : style)}`, document_type: doctype, enabled: 1, is_default: 0, style: style === "Blank" ? "Custom" : style,
			paper_size: "A4", orientation: "Portrait", margin_top: 10, margin_bottom: 14, margin_left: 10, margin_right: 10, copies: "", watermark_mode: "Status",
			show_page_numbers: 1, footer_text: "", reprint_label: 0, sync_print_format: 1, layout: [], theme: {} };
		const exists = (n) => this.boot.templates.some((t) => t.name === n);
		let n = base.template_name, i = 2;
		while (exists(n)) n = `${base.template_name} ${i++}`;
		base.template_name = n;
		const go = (extra) => this.load_meta(doctype).then(() => { this.t = Object.assign(base, extra || {}); this.hist = []; this.future = []; this.dirty = true; this.shell(); this.refresh(); });
		if (style === "Blank") return go();
		fpdApi("auto_design", { doctype, style }).then((r) => go({ ...r.page, layout: r.layout, theme: r.theme, style }));
	}

	open(name) {
		if (this.dirty && this.t && this.t.name !== name && !confirm(__("Discard unsaved changes?"))) return;
		fpdApi("template_data", { name }).then((t) => this.load_meta(t.document_type).then(() => {
			this.t = t;
			this.hist = [];
			this.future = [];
			this.dirty = false;
			this.sel = null;
			this.shell();
			this.refresh();
		}));
	}

	load_meta(dt) {
		if (this.metas[dt]) { this.meta = this.metas[dt]; return Promise.resolve(); }
		return fpdApi("doctype_meta", { doctype: dt }).then((m) => { this.metas[dt] = this.meta = m; });
	}

	// ------------------------------------------------------------ shell
	shell() {
		const t = this.t;
		this.$root.html(`
			<div class="fpd-top">
				<span class="logo">${fpdI("printer")}</span>
				<div style="margin-right:4px"><div class="ttl" data-name>${fpdEsc(t.template_name)}</div><div class="sub">${fpdEsc(__(t.document_type))}${t.name ? "" : " · " + __("not saved yet")}</div></div>
				<select class="fpd-in" data-switch><option value="">${__("Switch template…")}</option>${this.boot.templates.map((x) => `<option value="${fpdEsc(x.name)}" ${x.name === t.name ? "selected" : ""}>${fpdEsc(x.name)}</option>`).join("")}<option value="__new">+ ${__("New template")}</option></select>
				<span class="fpd-sep"></span>
				<span class="mu">${__("Preview with")}</span><div data-sample style="width:170px"></div>
				<span class="grow"></span>
				<button class="fpd-btn ic" data-act="undo" title="${__("Undo")} (Ctrl+Z)">${fpdI("undo")}</button>
				<button class="fpd-btn ic" data-act="redo" title="${__("Redo")} (Ctrl+Y)">${fpdI("redo")}</button>
				<div class="fpd-zoom"><button data-z="-1">−</button><span data-zl>100%</span><button data-z="1">+</button></div>
				<button class="fpd-btn" data-act="pdf" title="${__("Download a PDF with the preview document")}">${fpdI("pdf")}PDF</button>
				<div class="dropdown"><button class="fpd-btn ic" data-toggle="dropdown" title="${__("More")}">${fpdI("more")}</button>
					<ul class="dropdown-menu dropdown-menu-right">
						<li><a class="dropdown-item" data-act="dup">${__("Duplicate template")}</a></li>
						<li><a class="dropdown-item" data-act="export">${__("Export design (JSON)")}</a></li>
						<li><a class="dropdown-item" data-act="import">${__("Import design (JSON)")}</a></li>
						<li><a class="dropdown-item" data-act="redesign">${__("Rebuild with auto design…")}</a></li>
						<li><a class="dropdown-item" data-act="margins">${__("Show / hide margins")}</a></li>
						<li><a class="dropdown-item" data-act="home">${__("All templates")}</a></li>
						<li><a class="dropdown-item" data-act="settings">${__("Print settings")}</a></li>
						${t.name ? `<li><a class="dropdown-item text-danger" data-act="delete">${__("Delete template")}</a></li>` : ""}
					</ul></div>
				<button class="fpd-btn pri" data-act="save">${fpdI("save")}${__("Save")}<span class="dot hide" data-dirty></span></button>
			</div>
			<div class="fpd-main">
				<div class="fpd-panel fpd-left">
					<div class="fpd-ptabs">
						<button class="fpd-ptab on" data-lt="blocks">${fpdI("blocks")}${__("Blocks")}</button>
						<button class="fpd-ptab" data-lt="page">${fpdI("page")}${__("Page")}</button>
						<button class="fpd-ptab" data-lt="theme">${fpdI("palette")}${__("Theme")}</button>
						<button class="fpd-ptab" data-lt="layers">${fpdI("layers")}</button>
					</div>
					<div class="fpd-pbody" data-left></div>
				</div>
				<div class="fpd-center"><div class="fpd-stage show-margins" data-stage><div class="fpd-ind"></div><span class="fpd-loading hide" data-loading>${__("Updating…")}</span><div class="fpd-paper" data-paper></div></div></div>
				<div class="fpd-panel fpd-right" data-right></div>
			</div>`);
		const $r = this.$root;
		$r.find("[data-switch]").on("change", (e) => {
			const v = e.target.value;
			e.target.value = "";
			if (v === "__new") this.welcome(this.t.document_type);
			else if (v) this.open(v);
		});
		this.sample = frappe.ui.form.make_control({ parent: $r.find("[data-sample]"), df: { fieldtype: "Link", options: t.document_type, fieldname: "sample", placeholder: __("latest document"),
			change: () => { const v = this.sample.get_value(); if (v !== (this.t.sample_doc || "")) { this.t.sample_doc = v; this.refresh(); } } }, render_input: true });
		this.sample.set_value(t.sample_doc || "");
		this.sample.$wrapper.find(".form-group").css("margin", 0);
		this.sample.$wrapper.find(".control-label, .help-box").hide();
		$r.find('[data-act="undo"]').on("click", () => this.undo());
		$r.find('[data-act="redo"]').on("click", () => this.redo());
		$r.find("[data-z]").on("click", (e) => { this.user_zoom = true; this.set_zoom(this.zoom + 0.1 * +$(e.currentTarget).data("z")); });
		$r.find("[data-zl]").css("cursor", "pointer").attr("title", __("Fit to width")).on("click", () => { this.user_zoom = false; this.fit_zoom(); });
		$(window).off("resize.fpd").on("resize.fpd", frappe.utils.debounce(() => !this.user_zoom && this.fit_zoom(), 200));
		$r.find('[data-act="save"]').on("click", () => this.save());
		$r.find('[data-act="pdf"]').on("click", () => this.pdf());
		$r.find('[data-act="dup"]').on("click", () => this.duplicate());
		$r.find('[data-act="export"]').on("click", () => this.export_json());
		$r.find('[data-act="import"]').on("click", () => this.import_json());
		$r.find('[data-act="redesign"]').on("click", () => this.redesign());
		$r.find('[data-act="margins"]').on("click", () => $r.find("[data-stage]").toggleClass("show-margins"));
		$r.find('[data-act="home"]').on("click", () => this.welcome());
		$r.find('[data-act="settings"]').on("click", () => frappe.set_route("Form", "Smart Print Settings"));
		$r.find('[data-act="delete"]').on("click", () => this.remove_template());
		$r.find("[data-lt]").on("click", (e) => this.left_tab($(e.currentTarget).data("lt")));
		this.pw = null;
		this.bind_canvas();
		this.left_tab("blocks");
		this.props();
		this.update_buttons();
	}

	update_buttons() {
		this.$root.find('[data-act="undo"]').prop("disabled", !this.hist.length);
		this.$root.find('[data-act="redo"]').prop("disabled", !this.future.length);
		this.$root.find("[data-dirty]").toggleClass("hide", !this.dirty);
		this.$root.find("[data-name]").text(this.t.template_name || "");
	}

	set_zoom(z) {
		this.zoom = Math.min(2, Math.max(0.3, Math.round(z * 10) / 10));
		this.$root.find("[data-zl]").text(Math.round(this.zoom * 100) + "%");
		this.$root.find("[data-paper]").css("zoom", this.zoom);
	}

	fit_zoom() {
		const $s = this.$root.find("[data-stage]");
		if (!$s.length) return;
		const avail = $s[0].clientWidth - 40;
		const px = (this.pw || 210) * 3.7795;
		this.zoom = Math.max(0.3, Math.min(1.25, Math.floor((avail / px) * 100) / 100));
		this.$root.find("[data-zl]").text(Math.round(this.zoom * 100) + "%");
		this.$root.find("[data-paper]").css("zoom", this.zoom);
	}

	// ------------------------------------------------------------ tree helpers
	walk(list, fn, parent) {
		for (let i = 0; i < list.length; i++) {
			const b = list[i];
			if (fn(b, list, i, parent) === false) return false;
			if (b.children) for (const col of b.children) if (this.walk(col, fn, b) === false) return false;
		}
	}

	find(id) {
		let out = null;
		this.walk(this.t.layout, (b, list, i, parent) => { if (b.id === id) { out = { b, list, i, parent }; return false; } });
		return out;
	}

	contains(b, id) {
		let hit = false;
		if (b.children) b.children.forEach((col) => this.walk(col, (x) => { if (x.id === id) { hit = true; return false; } }));
		return hit;
	}

	new_block(type) {
		const c = this.cat[type];
		const b = { id: fpdId(), type, props: fpdClone(c ? c.props : {}), style: {} };
		if (type === "columns") b.children = [[], []];
		if (type === "table" && this.meta.tables.length) {
			const tb = this.meta.tables.find((x) => x.fieldname === "items") || this.meta.tables[0];
			b.props.table = tb.fieldname;
		}
		return b;
	}

	// ------------------------------------------------------------ history
	snap() {
		return JSON.stringify({ layout: this.t.layout, theme: this.t.theme, page: FPD_PAGE_KEYS.reduce((o, k) => ((o[k] = this.t[k]), o), {}) });
	}

	commit(group) {
		// call BEFORE changing; group merges rapid edits of the same input
		const now = Date.now();
		if (!(group && this._grp === group && now - this._grpAt < 1200)) {
			this.hist.push(this.snap());
			if (this.hist.length > 80) this.hist.shift();
			this.future = [];
		}
		this._grp = group;
		this._grpAt = now;
		this.dirty = true;
	}

	restore(s) {
		const o = JSON.parse(s);
		this.t.layout = o.layout;
		this.t.theme = o.theme;
		Object.assign(this.t, o.page);
		if (this.sel && !this.find(this.sel)) this.sel = null;
		this.dirty = true;
		this.left_tab(this.ltab);
		this.props();
		this.refresh();
	}

	undo() {
		if (!this.hist.length) return;
		this.future.push(this.snap());
		this.restore(this.hist.pop());
	}

	redo() {
		if (!this.future.length) return;
		this.hist.push(this.snap());
		this.restore(this.future.pop());
	}

	keys(e) {
		if (!this.t || frappe.get_route()[0] !== "smart-print-designer") return;
		const typing = $(e.target).is("input, textarea, select, [contenteditable]");
		const mod = e.ctrlKey || e.metaKey;
		if (mod && e.key.toLowerCase() === "s") { e.preventDefault(); return this.save(); }
		if (typing) return;
		if (mod && e.key.toLowerCase() === "z") { e.preventDefault(); return e.shiftKey ? this.redo() : this.undo(); }
		if (mod && e.key.toLowerCase() === "y") { e.preventDefault(); return this.redo(); }
		if (!this.sel) return;
		if (e.key === "Delete" || e.key === "Backspace") { e.preventDefault(); return this.act("delete"); }
		if (mod && e.key.toLowerCase() === "d") { e.preventDefault(); return this.act("dup"); }
		if (e.altKey && e.key === "ArrowUp") { e.preventDefault(); return this.act("up"); }
		if (e.altKey && e.key === "ArrowDown") { e.preventDefault(); return this.act("down"); }
		if (e.key === "Escape") { this.select(null); }
	}
}

// ================================================================ CANVAS
Object.assign(PrintDesigner.prototype, {
	payload() {
		const o = { layout: this.t.layout, theme: this.t.theme, name: this.t.name };
		FPD_PAGE_KEYS.forEach((k) => (o[k] = this.t[k]));
		return o;
	},

	refresh() {
		clearTimeout(this._rt);
		this._rt = setTimeout(() => this.render_canvas(), 180);
		this.update_buttons();
	},

	render_canvas() {
		const $p = this.$root.find("[data-paper]");
		if (!$p.length) return;
		const seq = (this._seq = (this._seq || 0) + 1);
		this.$root.find("[data-loading]").removeClass("hide");
		fpdApi("preview", { template: JSON.stringify(this.payload()), docname: this.t.sample_doc || null, design: 1 }).then((r) => {
			if (seq !== this._seq) return;
			const m = r.margins.map((x) => +x || 0);
			const first = this.pw !== r.width;
			this.pw = r.width;
			$p.css({ width: r.width + "mm", minHeight: r.height + "mm", padding: `${m[0]}mm ${m[1]}mm ${Math.max(m[2], 8)}mm ${m[3]}mm`, zoom: this.zoom });
			if (first && !this.user_zoom) this.fit_zoom();
			$p.html(`<div class="fpd-margin" style="inset:${m[0]}mm ${m[1]}mm ${m[2]}mm ${m[3]}mm"></div>` + r.html + (this.t.layout.length ? "" : `<div class="fpd-empty-canvas">${fpdI("cursor")}<div style="margin-top:6px"><b>${__("Drag blocks here")}</b></div><div>${__("or use Rebuild with auto design from the ⋯ menu")}</div></div>`));
			if (!this.t.sample_doc && r.doc && this.sample && !this.sample.get_value()) this.sample.$input.attr("placeholder", r.doc);
			$p.find(".fsp-b[data-bid]").each((i, el) => {
				el.setAttribute("draggable", "true");
				const f = this.find(el.dataset.bid);
				if (f) el.setAttribute("data-label", (this.cat[f.b.type] || {}).label || f.b.type);
			});
			this.mark_sel();
		}).finally(() => seq === this._seq && this.$root.find("[data-loading]").addClass("hide"));
	},

	mark_sel() {
		const $p = this.$root.find("[data-paper]");
		$p.find(".fsp-sel").removeClass("fsp-sel");
		if (this.sel) $p.find(`.fsp-b[data-bid="${this.sel}"]`).addClass("fsp-sel");
		this.$root.find(".fpd-tree .nd").removeClass("on").filter(`[data-n="${this.sel}"]`).addClass("on");
	},

	select(id) {
		this.sel = id;
		this.mark_sel();
		this.props();
	},

	bind_canvas() {
		const $s = this.$root.find("[data-stage]"), $ind = $s.find(".fpd-ind");
		$s.on("click", ".fsp-b[data-bid]", (e) => { e.stopPropagation(); e.preventDefault(); this.select(e.currentTarget.dataset.bid); });
		$s.on("click", (e) => { if (!$(e.target).closest(".fsp-b").length) this.select(null); });
		$s.on("dragstart", ".fsp-b[data-bid]", (e) => {
			e.stopPropagation();
			this.drag = { move: e.currentTarget.dataset.bid };
			e.originalEvent.dataTransfer.setData("text/plain", "fpd");
			e.originalEvent.dataTransfer.effectAllowed = "move";
			setTimeout(() => $(e.currentTarget).addClass("dragging"), 0);
		});
		$s.on("dragend", ".fsp-b", () => { $s.find(".dragging").removeClass("dragging"); $ind.hide(); this.drag = null; });
		$s.on("dragover", (e) => {
			if (!this.drag) return;
			e.preventDefault();
			const spot = this.drop_spot(e);
			this.spot = spot;
			if (!spot) return $ind.hide();
			const sr = $s[0].getBoundingClientRect();
			$ind.css({ display: "block", left: spot.x - sr.left + $s[0].scrollLeft, top: spot.y - sr.top + $s[0].scrollTop - 1, width: spot.w });
		});
		$s.on("dragleave", (e) => { if (e.target === $s[0]) $ind.hide(); });
		$s.on("drop", (e) => {
			if (!this.drag) return;
			e.preventDefault();
			$ind.hide();
			const spot = this.spot || this.drop_spot(e);
			if (spot) this.do_drop(spot);
			this.drag = null;
		});
	},

	drop_spot(e) {
		const $p = this.$root.find("[data-paper]");
		const pr = $p[0].getBoundingClientRect();
		const el = document.elementFromPoint(e.originalEvent.clientX, e.originalEvent.clientY);
		const $el = $(el);
		const moving = this.drag && this.drag.move;
		// empty column
		let $col = $el.closest(".fsp-col[data-col]");
		const $blk = $el.closest(".fsp-b[data-bid]");
		if ($blk.length && $col.length && !$.contains($col[0], $blk[0])) $col = $();
		if ($blk.length && (!$col.length || $.contains($col[0], $blk[0]))) {
			const id = $blk[0].dataset.bid;
			if (moving && (id === moving || this.contains(this.find(moving).b, id))) return null;
			const r = $blk[0].getBoundingClientRect();
			const after = e.originalEvent.clientY > r.top + r.height / 2;
			// dropping on a columns block itself (its padding) -> before/after it
			return { ref: id, after, x: r.left, y: after ? r.bottom + 2 : r.top - 2, w: r.width };
		}
		if ($col.length) {
			const [cid, idx] = $col[0].dataset.col.split(":");
			if (moving && (cid === moving || this.contains(this.find(moving).b, cid))) return null;
			const r = $col[0].getBoundingClientRect();
			const kids = $col.children(".fsp-b");
			const y = kids.length ? kids.last()[0].getBoundingClientRect().bottom + 2 : r.top + 6;
			return { col: cid, idx: +idx, x: r.left, y, w: r.width };
		}
		// anywhere else on paper -> append at end
		const kids = $p.find(".fsp-doc > .fsp-sheet > .fsp-b");
		const last = kids.last()[0];
		const y = last ? last.getBoundingClientRect().bottom + 2 : pr.top + 30;
		return { root: true, x: pr.left + 20, y, w: pr.width - 40 };
	},

	do_drop(spot) {
		this.commit();
		let block;
		if (this.drag.add) block = this.new_block(this.drag.add);
		else {
			const f = this.find(this.drag.move);
			if (!f) return;
			block = f.list.splice(f.i, 1)[0];
		}
		if (spot.ref) {
			const t = this.find(spot.ref);
			if (!t) this.t.layout.push(block);
			else t.list.splice(t.i + (spot.after ? 1 : 0), 0, block);
		} else if (spot.col) {
			const c = this.find(spot.col);
			c.b.children[spot.idx].push(block);
		} else this.t.layout.push(block);
		this.sel = block.id;
		if (this.ltab === "layers") this.left_tab("layers");
		this.props();
		this.refresh();
	},

	act(a) {
		const f = this.find(this.sel);
		if (!f) return;
		this.commit();
		if (a === "delete") { f.list.splice(f.i, 1); this.sel = null; }
		if (a === "dup") {
			const c = fpdClone(f.b);
			const reid = (b) => { b.id = fpdId(); (b.children || []).forEach((col) => col.forEach(reid)); };
			reid(c);
			f.list.splice(f.i + 1, 0, c);
			this.sel = c.id;
		}
		if (a === "up" && f.i > 0) [f.list[f.i - 1], f.list[f.i]] = [f.list[f.i], f.list[f.i - 1]];
		if (a === "down" && f.i < f.list.length - 1) [f.list[f.i + 1], f.list[f.i]] = [f.list[f.i], f.list[f.i + 1]];
		if (a === "out" && f.parent) {
			const p = this.find(f.parent.id);
			f.list.splice(f.i, 1);
			p.list.splice(p.i + 1, 0, f.b);
		}
		if (this.ltab === "layers") this.left_tab("layers");
		this.props();
		this.refresh();
	},
});

// ================================================================ LEFT PANEL
Object.assign(PrintDesigner.prototype, {
	left_tab(tab) {
		this.ltab = tab;
		this.$root.find("[data-lt]").removeClass("on").filter(`[data-lt="${tab}"]`).addClass("on");
		const $l = this.$root.find("[data-left]");
		this["left_" + tab]($l);
	},

	left_blocks($l) {
		const groups = {};
		this.boot.catalog.forEach((c) => (groups[c.group] = groups[c.group] || []).push(c));
		$l.html(Object.entries(groups).map(([g, items]) => `<div class="fpd-grp">${__(g)}</div><div class="fpd-pal">${items.map((c) => `<div class="fpd-pi" draggable="true" data-add="${c.type}" title="${__("Drag onto the page, or click to add at the end")}"><span class="ic">${fpdI(c.icon)}</span>${fpdEsc(__(c.label))}</div>`).join("")}</div>`).join("")
			+ `<div class="fpd-hint">${fpdI("cursor")} ${__("Drag a block onto the page. Drop it inside a Columns block to place things side by side. Click any block on the page to edit it.")}<br><br><b>${__("Shortcuts")}</b>: Del · Ctrl+D ${__("duplicate")} · Alt+↑/↓ ${__("move")} · Ctrl+Z / Ctrl+Y · Ctrl+S</div>`);
		$l.find("[data-add]").on("dragstart", (e) => { this.drag = { add: e.currentTarget.dataset.add }; e.originalEvent.dataTransfer.setData("text/plain", "fpd"); e.originalEvent.dataTransfer.effectAllowed = "copy"; })
			.on("dragend", () => { this.drag = null; this.$root.find(".fpd-ind").hide(); })
			.on("click", (e) => {
				this.commit();
				const b = this.new_block(e.currentTarget.dataset.add);
				const f = this.sel && this.find(this.sel);
				if (f) f.list.splice(f.i + 1, 0, b); else this.t.layout.push(b);
				this.sel = b.id;
				this.props();
				this.refresh();
			});
	},

	left_layers($l) {
		const rows = [];
		const rec = (list, depth) => list.forEach((b) => {
			const c = this.cat[b.type] || {};
			rows.push(`<div class="nd ${b.id === this.sel ? "on" : ""}" data-n="${b.id}" style="padding-left:${6 + depth * 14}px">${fpdI(c.icon)}${fpdEsc(__(c.label || b.type))}${b.cond && b.cond.field ? ` <span class="mu" title="${__("Has a condition")}">◐</span>` : ""}</div>`);
			(b.children || []).forEach((col, i) => { rows.push(`<div class="mu" style="padding-left:${18 + depth * 14}px;font-size:10px">${__("Column {0}", [i + 1])}</div>`); rec(col, depth + 2); });
		});
		rec(this.t.layout, 0);
		$l.html(`<div class="fpd-tree">${rows.join("") || `<div class="mu">${__("No blocks yet")}</div>`}</div>`);
		$l.find("[data-n]").on("click", (e) => {
			this.select(e.currentTarget.dataset.n);
			const el = this.$root.find(`.fsp-b[data-bid="${this.sel}"]`)[0];
			el && el.scrollIntoView({ block: "center", behavior: "smooth" });
		});
	},

	left_page($l) {
		const t = this.t;
		const papers = this.boot.papers.map((p) => `<option ${t.paper_size === p ? "selected" : ""}>${p}</option>`).join("");
		const pf = this.meta.fields.filter((f) => ["Link", "Select", "Data"].includes(f.fieldtype));
		$l.html(`
			<div class="fpd-f"><label class="lb">${__("Template name")}</label><input class="fpd-in" data-k="template_name" value="${fpdEsc(t.template_name)}"></div>
			<label class="fpd-chk"><input type="checkbox" data-k="enabled" ${t.enabled ? "checked" : ""}>${__("Enabled")}</label>
			<label class="fpd-chk"><input type="checkbox" data-k="is_default" ${t.is_default ? "checked" : ""}>${__("Default template for {0}", [__(t.document_type)])}</label>
			<div class="fpd-grp">${__("Paper")}</div>
			<div class="fpd-grid2"><div><label class="lb">${__("Size")}</label><select class="fpd-in" data-k="paper_size">${papers}</select></div>
				<div><label class="lb">${__("Orientation")}</label><select class="fpd-in" data-k="orientation"><option ${t.orientation !== "Landscape" ? "selected" : ""} value="Portrait">${__("Portrait")}</option><option ${t.orientation === "Landscape" ? "selected" : ""} value="Landscape">${__("Landscape")}</option></select></div></div>
			<div class="fpd-grid2 ${t.paper_size === "Custom" ? "" : "hide"}" style="margin-top:6px"><div><label class="lb">${__("Width mm")}</label><input class="fpd-in" type="number" data-k="page_width" value="${t.page_width || ""}"></div><div><label class="lb">${__("Height mm")}</label><input class="fpd-in" type="number" data-k="page_height" value="${t.page_height || ""}"></div></div>
			<label class="lb" style="margin-top:8px">${__("Margins (mm): top · right · bottom · left")}</label>
			<div class="fpd-grid4">${["margin_top", "margin_right", "margin_bottom", "margin_left"].map((k) => `<input class="fpd-in" type="number" step="1" min="0" data-k="${k}" value="${t[k] ?? ""}">`).join("")}</div>
			<div class="fpd-grp">${__("Copies")}</div>
			<div class="fpd-f"><textarea class="fpd-in" data-k="copies" rows="3" placeholder="${__("One label per line, e.g.\nOriginal for Recipient\nDuplicate for Transporter")}">${fpdEsc(t.copies || "")}</textarea></div>
			<div class="fpd-grp">${__("Watermark & footer")}</div>
			<div class="fpd-f"><select class="fpd-in" data-k="watermark_mode"><option value="Status" ${t.watermark_mode === "Status" ? "selected" : ""}>${__("By status (DRAFT / CANCELLED)")}</option><option value="Custom" ${t.watermark_mode === "Custom" ? "selected" : ""}>${__("Custom text")}</option><option value="None" ${t.watermark_mode === "None" ? "selected" : ""}>${__("None")}</option></select></div>
			<div class="fpd-f ${t.watermark_mode === "Custom" ? "" : "hide"}"><input class="fpd-in" data-k="watermark_text" value="${fpdEsc(t.watermark_text || "")}" placeholder="${__("e.g. CONFIDENTIAL")}"></div>
			<label class="fpd-chk"><input type="checkbox" data-k="show_page_numbers" ${t.show_page_numbers ? "checked" : ""}>${__("Page numbers (Page 1 of 3)")}</label>
			<label class="fpd-chk"><input type="checkbox" data-k="reprint_label" ${t.reprint_label ? "checked" : ""}>${__("Mark reprints as DUPLICATE")}</label>
			<div class="fpd-f"><label class="lb">${__("Footer text (every page)")}</label><input class="fpd-in" data-k="footer_text" value="${fpdEsc(t.footer_text || "")}" placeholder="${__("e.g. Thank you for your business")}"></div>
			<div class="fpd-grp">${__("Use this template when")}</div>
			<div class="fpd-grid2"><div><label class="lb">${__("Field")}</label><select class="fpd-in" data-k="rule_field"><option value="">${__("Always")}</option>${pf.map((f) => `<option value="${f.fieldname}" ${t.rule_field === f.fieldname ? "selected" : ""}>${fpdEsc(f.label)}</option>`).join("")}</select></div>
				<div><label class="lb">${__("Equals")}</label><input class="fpd-in" data-k="rule_value" value="${fpdEsc(t.rule_value || "")}"></div></div>
			<label class="fpd-chk" style="margin-top:8px"><input type="checkbox" data-k="sync_print_format" ${t.sync_print_format ? "checked" : ""}>${__("Also use in the standard Print menu, Email and PDF")}</label>`);
		$l.find("[data-k]").on("input change", (e) => {
			const k = e.target.dataset.k;
			const v = e.target.type === "checkbox" ? (e.target.checked ? 1 : 0) : e.target.type === "number" ? (e.target.value === "" ? null : +e.target.value) : e.target.value;
			this.commit("page:" + k);
			this.t[k] = v;
			if (["paper_size", "watermark_mode"].includes(k) && e.type === "change") this.left_page($l);
			if (k === "paper_size" && String(v).startsWith("Thermal")) { Object.assign(this.t, { margin_top: 4, margin_bottom: 6, margin_left: 3, margin_right: 3 }); this.left_page($l); }
			this.refresh();
		});
	},

	left_theme($l) {
		const th = this.t.theme || (this.t.theme = {});
		const pre = Object.assign({}, this.boot.default_theme, this.boot.presets[this.t.style] || {});
		const v = (k, d) => (th[k] != null ? th[k] : pre[k] != null ? pre[k] : d);
		const colors = [["primary", __("Accent colour"), "#1d4ed8"], ["color", __("Text colour"), "#111827"], ["muted", __("Light text"), "#6b7280"], ["line", __("Lines"), "#e5e7eb"], ["head_bg", __("Table header"), "#f3f4f6"], ["head_color", __("Table header text"), "#111827"]];
		$l.html(`<div class="fpd-grp">${__("Style presets")}</div>
			<div class="fpd-styles">${this.boot.styles.map((s) => this.style_card(s, this.t.style === s)).join("")}</div>
			<div class="fpd-grid2"><div><label class="lb">${__("Font")}</label><select class="fpd-in" data-th="font">${this.boot.fonts.map((f) => `<option ${v("font", "Inter") === f ? "selected" : ""}>${f}</option>`).join("")}</select></div>
				<div><label class="lb">${__("Base size (pt)")}</label><input class="fpd-in" type="number" step="0.5" min="6" max="16" data-th="size" value="${v("size", 9)}"></div></div>
			<div class="fpd-f" style="margin-top:8px"><label class="lb">${__("Table style")}</label><div class="fpd-seg" data-seg="table">${["grid", "lines", "zebra", "minimal", "boxed"].map((s) => `<button data-v="${s}" class="${v("table", "lines") === s ? "on" : ""}">${__(s[0].toUpperCase() + s.slice(1))}</button>`).join("")}</div></div>
			<div class="fpd-f"><label class="lb">${__("Titles")}</label><div class="fpd-seg" data-seg="title_case"><button data-v="upper" class="${v("title_case", "upper") === "upper" ? "on" : ""}">AA</button><button data-v="normal" class="${v("title_case") === "normal" ? "on" : ""}">Aa</button></div></div>
			${colors.map(([k, l, d]) => `<div class="fpd-f row2" style="flex-wrap:nowrap"><input type="color" class="fpd-in" data-th="${k}" value="${v(k, d)}"><label class="lb grow" style="margin:0">${l}</label><code style="font-size:10px">${v(k, d)}</code></div>`).join("")}`);
		$l.find("[data-style]").on("click", (e) => {
			const s = e.currentTarget.dataset.style;
			this.commit();
			this.t.style = s;
			this.t.theme = {};
			this.left_theme($l);
			this.refresh();
		});
		$l.find("[data-th]").on("input change", (e) => {
			const k = e.target.dataset.th;
			this.commit("th:" + k);
			th[k] = e.target.type === "number" ? +e.target.value : e.target.value;
			this.t.style = this.t.style === "Custom" ? "Custom" : this.t.style;
			$(e.target).siblings("code").text(e.target.value);
			this.refresh();
		});
		$l.find("[data-seg] button").on("click", (e) => {
			const k = $(e.currentTarget).parent().data("seg");
			this.commit();
			th[k] = e.currentTarget.dataset.v;
			$(e.currentTarget).addClass("on").siblings().removeClass("on");
			this.refresh();
		});
	},
});

// ================================================================ PROPERTIES
Object.assign(PrintDesigner.prototype, {
	fopts(kind, cur, meta) {
		const fields = (meta || this.meta).fields;
		const pick = {
			any: () => true,
			num: (f) => ["Currency", "Float", "Int", "Percent"].includes(f.fieldtype),
			text: (f) => ["Small Text", "Text", "Text Editor", "Long Text", "HTML Editor", "Data"].includes(f.fieldtype),
			link: (f) => ["Link", "Dynamic Link"].includes(f.fieldtype),
			image: (f) => ["Attach Image", "Attach", "Data"].includes(f.fieldtype),
		}[kind] || (() => true);
		return fields.filter(pick).map((f) => `<option value="${f.fieldname}" ${cur === f.fieldname ? "selected" : ""}>${fpdEsc(f.label)} (${f.fieldname})</option>`).join("");
	},

	props() {
		const $r = this.$root.find("[data-right]");
		if (!$r.length) return;
		const f = this.sel && this.find(this.sel);
		if (!f) {
			return $r.html(`<div class="fpd-nosel">${fpdI("cursor")}<div style="margin-top:6px"><b>${__("Select a block")}</b></div><div>${__("Click any part of the page to change its content, look and when it shows.")}</div>
				<div class="fpd-hint" style="margin-top:14px;text-align:left">${__("Tip: fields with a dot pull data from a linked record, e.g. customer.tax_id or item_code.brand.")}</div></div>`);
		}
		const b = f.b, c = this.cat[b.type] || {};
		$r.html(`<div class="fpd-ph"><span class="ic">${fpdI(c.icon)}</span><b class="grow">${fpdEsc(__(c.label || b.type))}</b>
				<button class="fpd-btn sm ic" data-a="up" title="${__("Move up")}">${fpdI("up")}</button><button class="fpd-btn sm ic" data-a="down" title="${__("Move down")}">${fpdI("down")}</button>
				${f.parent ? `<button class="fpd-btn sm" data-a="out" title="${__("Move out of the columns")}">↖</button>` : ""}
				<button class="fpd-btn sm ic" data-a="dup" title="${__("Duplicate")}">${fpdI("copy")}</button><button class="fpd-btn sm ic bad" data-a="delete" title="${__("Delete")}">${fpdI("trash")}</button></div>
			<div class="fpd-pbody" style="padding:0">
				<div class="fpd-sec" data-sec="content"><h5>${__("Content")}<span class="car">${fpdI("car")}</span></h5><div data-content></div></div>
				<div class="fpd-sec ${this.closed_style ? "closed" : ""}" data-sec="style"><h5>${__("Style")}<span class="car">${fpdI("car")}</span></h5><div data-style></div></div>
				<div class="fpd-sec ${b.cond && b.cond.field ? "" : "closed"}" data-sec="cond"><h5>${__("Show when")}<span class="car">${fpdI("car")}</span></h5><div data-cond></div></div>
			</div>`);
		$r.find("[data-a]").on("click", (e) => this.act(e.currentTarget.dataset.a));
		$r.find(".fpd-sec > h5").on("click", (e) => { const $s = $(e.currentTarget).parent().toggleClass("closed"); if ($s.data("sec") === "style") this.closed_style = $s.hasClass("closed"); });
		this.content_form($r.find("[data-content]"), b);
		this.style_form($r.find("[data-style]"), b);
		this.cond_form($r.find("[data-cond]"), b);
	},

	// generic form builder -------------------------------------------------
	form($w, obj, specs, group, after) {
		$w.html(specs.map((s) => this.ctl(obj, s)).join(""));
		$w.find("[data-p]").on("input change", (e) => {
			const k = e.target.dataset.p;
			const el = e.target;
			let v = el.type === "checkbox" ? (el.checked ? 1 : 0) : el.type === "number" ? (el.value === "" ? null : +el.value) : el.value;
			if (e.type === "input" && (el.tagName === "SELECT" || el.type === "checkbox")) return;
			this.commit(group + k);
			obj[k] = v;
			after && after(k, v);
			this.refresh();
		});
		$w.find("[data-seg] button").on("click", (e) => {
			const k = $(e.currentTarget).parent().data("seg");
			this.commit();
			obj[k] = e.currentTarget.dataset.v;
			$(e.currentTarget).addClass("on").siblings().removeClass("on");
			after && after(k, obj[k]);
			this.refresh();
		});
	},

	ctl(obj, s) {
		const v = obj[s.k];
		const lab = s.label ? `<label class="lb">${s.label}</label>` : "";
		const w = (inner) => `<div class="fpd-f" ${s.half ? 'style="display:inline-block;width:48%;margin-right:2%;vertical-align:top"' : ""}>${lab}${inner}</div>`;
		switch (s.t) {
			case "check": return `<label class="fpd-chk"><input type="checkbox" data-p="${s.k}" ${+v ? "checked" : ""}>${s.label}</label>`;
			case "num": return w(`<input class="fpd-in" type="number" step="${s.step || 1}" data-p="${s.k}" value="${v ?? ""}" placeholder="${s.ph || ""}">`);
			case "area": return w(`<textarea class="fpd-in" rows="${s.rows || 4}" data-p="${s.k}" placeholder="${fpdEsc(s.ph || "")}">${fpdEsc(v || "")}</textarea>`);
			case "color": return w(`<div class="row2" style="flex-wrap:nowrap"><input type="color" class="fpd-in" data-p="${s.k}" value="${v || s.def || "#000000"}"><button class="fpd-btn sm" data-clear="${s.k}">${__("Reset")}</button></div>`);
			case "sel": return w(`<select class="fpd-in" data-p="${s.k}">${s.opts.map((o) => { const [val, l] = Array.isArray(o) ? o : [o, o]; return `<option value="${fpdEsc(val)}" ${String(v ?? "") === String(val) ? "selected" : ""}>${fpdEsc(l)}</option>`; }).join("")}</select>`);
			case "field": return w(`<select class="fpd-in" data-p="${s.k}">${s.empty !== false ? `<option value="">${s.empty || "—"}</option>` : ""}${s.extra || ""}${this.fopts(s.kind || "any", v, s.meta)}</select>`);
			case "seg": return w(`<div class="fpd-seg" data-seg="${s.k}">${s.opts.map(([val, l]) => `<button data-v="${val}" class="${String(v) === String(val) ? "on" : ""}">${l}</button>`).join("")}</div>`);
			case "html": return s.html;
			default: return w(`<input class="fpd-in" data-p="${s.k}" value="${fpdEsc(v ?? "")}" placeholder="${fpdEsc(s.ph || "")}">`);
		}
	},

	// content per block type ----------------------------------------------
	content_form($w, b) {
		const p = b.props;
		const party = [["auto", __("Automatic")]].concat(this.meta.fields.filter((f) => f.fieldtype === "Link").map((f) => [f.fieldname, `${f.label} (${f.fieldname})`]));
		const addr = [["auto", __("Automatic")]].concat(this.meta.fields.filter((f) => ["Small Text", "Text", "Text Editor"].includes(f.fieldtype)).map((f) => [f.fieldname, f.label]));
		const S = {
			header: [{ t: "seg", k: "layout", label: __("Layout"), opts: [["split", __("Logo left · details right")], ["left", __("Side by side")], ["center", __("Centred")]] },
				{ t: "check", k: "logo", label: __("Show logo") }, { t: "num", k: "logo_height", label: __("Logo height (mm)"), half: 1 }, { t: "text", k: "logo_url", label: __("Other logo URL"), half: 1, ph: __("company logo") },
				{ t: "check", k: "show_name", label: __("Company name") }, { t: "check", k: "show_address", label: __("Address") }, { t: "check", k: "show_contact", label: __("Phone · email · website") },
				{ t: "check", k: "show_tax_id", label: __("Tax ID / NTN") }, { t: "text", k: "tagline", label: __("Tagline") }],
			title: [{ t: "text", k: "text", label: __("Title"), ph: __(this.t.document_type) }, { t: "num", k: "size", label: __("Size (pt)") },
				{ t: "check", k: "show_number", label: __("Document number") }, { t: "check", k: "show_date", label: __("Date") }, { t: "check", k: "show_status", label: __("Status") }],
			party: [{ t: "text", k: "title", label: __("Heading") }, { t: "sel", k: "party_field", label: __("Party field"), opts: party }, { t: "sel", k: "address_field", label: __("Address"), opts: addr },
				{ t: "check", k: "show_contact", label: __("Contact person, phone, email") }, { t: "check", k: "show_tax_id", label: __("Tax ID / NTN") }],
			field: [{ t: "field", k: "field", label: __("Field") }, { t: "text", k: "label", label: __("Label (optional)") }, { t: "check", k: "show_label", label: __("Show label") }],
			terms: [{ t: "field", k: "field", label: __("Field"), kind: "text", empty: false }, { t: "text", k: "title", label: __("Heading") }],
			image: [{ t: "seg", k: "source", label: __("Image from"), opts: [["url", __("Upload / URL")], ["field", __("Document field")]] },
				...(p.source === "field" ? [{ t: "field", k: "field", label: __("Field"), kind: "image" }] : [{ t: "text", k: "url", label: __("Image URL") }, { t: "html", html: `<button class="fpd-btn sm" data-upload style="margin:-2px 0 8px">${fpdI("image")}${__("Upload image")}</button>` }]),
				{ t: "num", k: "width", label: __("Width (mm)"), half: 1 }, { t: "sel", k: "align", label: __("Align"), opts: ["left", "center", "right"], half: 1 }],
			qr: [{ t: "sel", k: "content", label: __("QR contains"), opts: [["doc_url", __("Link to this document")], ["field", __("A field value")], ["custom", __("Custom text")]] },
				...(p.content === "field" ? [{ t: "field", k: "field", label: __("Field") }] : p.content === "custom" ? [{ t: "area", k: "custom", label: __("Text (fields allowed)"), rows: 3, ph: "{{ doc.name }} | {{ doc.grand_total }}" }] : []),
				{ t: "num", k: "size", label: __("Size (mm)"), half: 1 }, { t: "text", k: "caption", label: __("Caption"), half: 1 }],
			barcode: [{ t: "field", k: "field", label: __("Value from"), empty: false }, { t: "num", k: "height", label: __("Height (mm)"), half: 1 }, { t: "check", k: "show_text", label: __("Show text under barcode") }],
			stamp: [{ t: "seg", k: "mode", label: __("Stamp"), opts: [["status", __("Automatic (PAID / UNPAID / DRAFT)")], ["custom", __("Custom")]] },
				...(p.mode === "custom" ? [{ t: "text", k: "text", label: __("Text") }] : []), { t: "color", k: "color", label: __("Colour") }, { t: "sel", k: "align", label: __("Align"), opts: ["left", "center", "right"] }],
			columns: [{ t: "sel", k: "ratio", label: __("Columns"), opts: [["1:1", "½ · ½"], ["2:1", "⅔ · ⅓"], ["1:2", "⅓ · ⅔"], ["3:2", "60% · 40%"], ["2:3", "40% · 60%"], ["1:1:1", "⅓ · ⅓ · ⅓"], ["1:2:1", "¼ · ½ · ¼"], ["1:1:1:1", "¼ × 4"]] },
				{ t: "num", k: "gap", label: __("Gap (mm)") }],
			divider: [{ t: "seg", k: "line", label: __("Line"), opts: [["solid", "———"], ["dashed", "- - -"], ["dotted", "· · ·"], ["double", "═"]] }, { t: "num", k: "thickness", label: __("Thickness (px)"), half: 1 }, { t: "color", k: "color", label: __("Colour") }],
			spacer: [{ t: "num", k: "height", label: __("Height (mm)") }],
			page_break: [{ t: "html", html: `<div class="fpd-hint">${__("Everything after this block starts on a new page.")}</div>` }],
		};
		if (["text", "bank", "html"].includes(b.type)) return this.text_form($w, b);
		if (b.type === "fields") return this.fields_form($w, b);
		if (b.type === "table") return this.table_form($w, b);
		if (b.type === "totals") return this.totals_form($w, b);
		if (b.type === "signature") return this.labels_form($w, b);
		this.form($w, p, S[b.type] || [], b.id + ":", (k) => {
			if (k === "ratio") this.fix_columns(b);
			if (["source", "content", "mode", "ratio"].includes(k)) this.content_form($w, b);
		});
		$w.find("[data-clear]").on("click", (e) => { this.commit(); p[e.currentTarget.dataset.clear] = ""; this.refresh(); });
		$w.find("[data-upload]").on("click", () => new frappe.ui.FileUploader({ allow_multiple: false, make_attachments_public: true, restrictions: { allowed_file_types: ["image/*"] },
			on_success: (file) => { this.commit(); p.url = file.file_url; this.content_form($w, b); this.refresh(); } }));
	},

	fix_columns(b) {
		const n = String(b.props.ratio || "1:1").split(":").length;
		b.children = b.children || [];
		while (b.children.length < n) b.children.push([]);
		if (b.children.length > n) {
			const extra = b.children.splice(n).flat();
			b.children[n - 1].push(...extra);
		}
	},

	text_form($w, b) {
		const p = b.props;
		$w.html(`<div class="fpd-f"><label class="lb">${b.type === "html" ? __("HTML") : __("Text")}</label><textarea class="fpd-in" rows="${b.type === "html" ? 9 : 6}" data-txt style="${b.type === "html" ? "font-family:monospace;font-size:11px" : ""}">${fpdEsc(p.html || "")}</textarea></div>
			<div class="row2"><select class="fpd-in grow" data-ins style="height:26px"><option value="">${__("Insert a field…")}</option>${this.fopts("any")}</select></div>
			<div class="fpd-hint" style="margin-top:8px">${__("You can use simple HTML like <b>bold</b> and <br>. Fields: {{ doc.fieldname }}. Conditions: {% if doc.status == 'Paid' %}…{% endif %}")}</div>`);
		const $ta = $w.find("[data-txt]");
		$ta.on("input", () => { this.commit(b.id + ":html"); p.html = $ta.val(); this.refresh(); });
		$w.find("[data-ins]").on("change", (e) => {
			const f = e.target.value;
			e.target.value = "";
			if (!f) return;
			const el = $ta[0], tok = `{{ doc.get_formatted("${f}") }}`;
			const s = el.selectionStart ?? el.value.length;
			el.value = el.value.slice(0, s) + tok + el.value.slice(el.selectionEnd ?? s);
			$ta.trigger("input").focus();
		});
	},

	sortable_list($list, arr, rerender) {
		let from = null;
		$list.find(".fpd-li").each((i, el) => {
			el.setAttribute("draggable", "true");
			el.addEventListener("dragstart", (e) => { from = i; e.dataTransfer.setData("text/plain", "row"); e.stopPropagation(); });
			el.addEventListener("dragover", (e) => { if (from === null) return; e.preventDefault(); el.classList.add("drag-over"); });
			el.addEventListener("dragleave", () => el.classList.remove("drag-over"));
			el.addEventListener("drop", (e) => {
				e.preventDefault();
				e.stopPropagation();
				el.classList.remove("drag-over");
				if (from === null || from === i) return;
				this.commit();
				const [x] = arr.splice(from, 1);
				arr.splice(i, 0, x);
				from = null;
				rerender();
				this.refresh();
			});
		});
		$list.find("[data-rm]").on("click", (e) => { this.commit(); arr.splice(+e.currentTarget.dataset.rm, 1); rerender(); this.refresh(); });
	},

	fields_form($w, b) {
		const p = b.props;
		p.fields = p.fields || [];
		const draw = () => {
			$w.html(`<div class="fpd-f"><label class="lb">${__("Fields")} <span class="mu">(${__("drag to reorder")})</span></label><div class="fpd-list" data-list>
				${p.fields.map((f, i) => `<div class="fpd-li"><span class="hdl">${fpdI("drag")}</span><div class="body"><select class="fpd-in" data-i="${i}" data-k="field">${this.fopts("any", f.field)}</select>
					<input class="fpd-in" data-i="${i}" data-k="label" value="${fpdEsc(f.label || "")}" placeholder="${__("Label (optional)")}"></div><button class="fpd-btn sm ic bad" data-rm="${i}">${fpdI("x")}</button></div>`).join("")}</div>
				<select class="fpd-in" data-add style="margin-top:6px"><option value="">+ ${__("Add a field…")}</option>${this.fopts("any")}</select></div>
				<div data-rest></div>`);
			this.form($w.find("[data-rest]"), p, [{ t: "seg", k: "columns", label: __("Columns"), opts: [[1, "1"], [2, "2"], [3, "3"], [4, "4"]] },
				{ t: "seg", k: "label_position", label: __("Labels"), opts: [["left", __("Beside")], ["top", __("Above")]] }, { t: "check", k: "hide_empty", label: __("Hide empty fields") }], b.id + ":");
			$w.find("[data-add]").on("change", (e) => { if (!e.target.value) return; this.commit(); p.fields.push({ field: e.target.value }); draw(); this.refresh(); });
			$w.find("[data-i]").on("input change", (e) => { const d = e.target.dataset; this.commit(b.id + d.i + d.k); p.fields[+d.i][d.k] = e.target.value; this.refresh(); });
			this.sortable_list($w.find("[data-list]"), p.fields, draw);
		};
		draw();
	},

	table_form($w, b) {
		const p = b.props;
		p.columns = p.columns || [];
		const tb = this.meta.tables.find((x) => x.fieldname === p.table) || this.meta.tables[0];
		if (!tb) return $w.html(`<div class="fpd-hint">${__("This document type has no tables.")}</div>`);
		const cm = { fields: tb.fields };
		const draw = () => {
			$w.html(`<div class="fpd-f"><label class="lb">${__("Table")}</label><select class="fpd-in" data-tb>${this.meta.tables.map((x) => `<option value="${x.fieldname}" ${x.fieldname === tb.fieldname ? "selected" : ""}>${fpdEsc(x.label)}</option>`).join("")}</select></div>
				<div class="fpd-f"><label class="lb">${__("Columns")} <span class="mu">(${__("drag to reorder")})</span></label><div class="fpd-list" data-list>
				${p.columns.map((c, i) => `<div class="fpd-li"><span class="hdl">${fpdI("drag")}</span><div class="body">
					<select class="fpd-in" data-i="${i}" data-k="field">${this.fopts("any", c.field, cm)}</select>
					<div class="xs"><input class="fpd-in" data-i="${i}" data-k="label" value="${fpdEsc(c.label || "")}" placeholder="${__("Heading")}">
						<input class="fpd-in" type="number" data-i="${i}" data-k="width" value="${c.width || ""}" placeholder="%" title="${__("Width %")}">
						<select class="fpd-in" data-i="${i}" data-k="align">${[["", __("Auto")], ["left", "⇤"], ["center", "↔"], ["right", "⇥"]].map(([v, l]) => `<option value="${v}" ${(c.align || "") === v ? "selected" : ""}>${l}</option>`).join("")}</select></div>
					<select class="fpd-in" data-i="${i}" data-k="sub"><option value="">${__("Second line: none")}</option>${this.fopts("any", c.sub, cm)}</select>
					</div><button class="fpd-btn sm ic bad" data-rm="${i}">${fpdI("x")}</button></div>`).join("")}</div>
				<div class="row2" style="margin-top:6px"><select class="fpd-in grow" data-add><option value="">+ ${__("Add a column…")}</option>${this.fopts("any", null, cm)}</select><button class="fpd-btn sm" data-auto title="${__("Pick sensible columns automatically")}">${fpdI("spark")}${__("Auto")}</button></div></div>
				<div data-rest></div>`);
			this.form($w.find("[data-rest]"), p, [{ t: "check", k: "sr", label: __("Row numbers (#)") }, { t: "check", k: "total_row", label: __("Totals row (sums numbers)") },
				{ t: "sel", k: "table_style", label: __("Table style"), opts: [["", __("From theme")], ["grid", __("Grid")], ["lines", __("Lines")], ["zebra", __("Striped")], ["minimal", __("Minimal")], ["boxed", __("Boxed")]] },
				{ t: "text", k: "empty_text", label: __("Text when there are no rows") }], b.id + ":");
			$w.find("[data-tb]").on("change", (e) => { this.commit(); p.table = e.target.value; p.columns = []; this.table_form($w, b); this.refresh(); });
			$w.find("[data-add]").on("change", (e) => { if (!e.target.value) return; this.commit(); p.columns.push({ field: e.target.value }); draw(); this.refresh(); });
			$w.find("[data-auto]").on("click", () => {
				this.commit();
				const pref = ["item_name", "item_code", "description", "qty", "uom", "rate", "discount_percentage", "amount"];
				const have = tb.fields.map((f) => f.fieldname);
				let cols = pref.filter((f) => have.includes(f));
				if (cols.includes("item_name") && cols.includes("item_code")) cols = cols.filter((f) => f !== "item_code");
				const main = cols.find((f) => ["item_name", "item_code"].includes(f));
				p.columns = cols.filter((f) => f !== "description").map((f) => (f === main ? { field: f, label: __("Item"), sub: have.includes("description") ? "description" : "", width: 40 } : { field: f }));
				if (!p.columns.length) p.columns = tb.fields.slice(0, 5).map((f) => ({ field: f.fieldname }));
				draw();
				this.refresh();
			});
			$w.find("[data-i]").on("input change", (e) => {
				const d = e.target.dataset;
				if (e.type === "input" && e.target.tagName === "SELECT") return;
				this.commit(b.id + d.i + d.k);
				p.columns[+d.i][d.k] = e.target.type === "number" ? (e.target.value === "" ? null : +e.target.value) : e.target.value;
				this.refresh();
			});
			this.sortable_list($w.find("[data-list]"), p.columns, draw);
		};
		if (!p.table) p.table = tb.fieldname;
		draw();
	},

	totals_form($w, b) {
		const p = b.props;
		p.rows = p.rows || [];
		const draw = () => {
			$w.html(`<div class="fpd-f"><label class="lb">${__("Rows")} <span class="mu">${p.rows.length ? "" : "(" + __("automatic") + ")"}</span></label><div class="fpd-list" data-list>
				${p.rows.map((r, i) => `<div class="fpd-li"><span class="hdl">${fpdI("drag")}</span><div class="body"><select class="fpd-in" data-i="${i}" data-k="field">${this.fopts("num", r.field)}</select>
					<div class="row2" style="flex-wrap:nowrap"><input class="fpd-in" data-i="${i}" data-k="label" value="${fpdEsc(r.label || "")}" placeholder="${__("Label")}"><label class="fpd-chk" style="margin:0"><input type="checkbox" data-i="${i}" data-k="bold" ${+r.bold ? "checked" : ""}>B</label></div></div>
					<button class="fpd-btn sm ic bad" data-rm="${i}">${fpdI("x")}</button></div>`).join("")}</div>
				<select class="fpd-in" data-add style="margin-top:6px"><option value="">+ ${__("Add a total…")}</option>${this.fopts("num")}</select></div><div data-rest></div>`);
			this.form($w.find("[data-rest]"), p, [{ t: "check", k: "in_words", label: __("Amount in words") }, { t: "check", k: "hide_zero", label: __("Hide zero amounts") },
				{ t: "check", k: "highlight_last", label: __("Highlight the last row") }, { t: "num", k: "width", label: __("Width (%)") }], b.id + ":");
			$w.find("[data-add]").on("change", (e) => { if (!e.target.value) return; this.commit(); p.rows.push({ field: e.target.value }); draw(); this.refresh(); });
			$w.find("[data-i]").on("input change", (e) => {
				const d = e.target.dataset;
				if (e.type === "input" && (e.target.tagName === "SELECT" || e.target.type === "checkbox")) return;
				this.commit(b.id + d.i + d.k);
				p.rows[+d.i][d.k] = e.target.type === "checkbox" ? (e.target.checked ? 1 : 0) : e.target.value;
				this.refresh();
			});
			this.sortable_list($w.find("[data-list]"), p.rows, draw);
		};
		draw();
	},

	labels_form($w, b) {
		const p = b.props;
		p.labels = p.labels || [];
		const draw = () => {
			$w.html(`<div class="fpd-f"><label class="lb">${__("Signature lines")}</label><div class="fpd-list" data-list>${p.labels.map((l, i) => `<div class="fpd-li"><span class="hdl">${fpdI("drag")}</span><div class="body"><input class="fpd-in" data-i="${i}" value="${fpdEsc(l)}"></div><button class="fpd-btn sm ic bad" data-rm="${i}">${fpdI("x")}</button></div>`).join("")}</div>
				<button class="fpd-btn sm" data-add style="margin-top:6px">${fpdI("plus")}${__("Add line")}</button></div><div data-rest></div>`);
			this.form($w.find("[data-rest]"), p, [{ t: "check", k: "show_user", label: __("Print the creator's name on the first line") }], b.id + ":");
			$w.find("[data-add]").on("click", () => { this.commit(); p.labels.push(__("Signature")); draw(); this.refresh(); });
			$w.find("[data-i]").on("input", (e) => { this.commit(b.id + "l" + e.target.dataset.i); p.labels[+e.target.dataset.i] = e.target.value; this.refresh(); });
			this.sortable_list($w.find("[data-list]"), p.labels, draw);
		};
		draw();
	},

	style_form($w, b) {
		b.style = b.style || {};
		this.form($w, b.style, [
			{ t: "seg", k: "align", label: __("Align"), opts: [["", "—"], ["left", "⇤"], ["center", "↔"], ["right", "⇥"]] },
			{ t: "num", k: "font_size", label: __("Font size (pt)"), half: 1, step: 0.5, ph: __("theme") },
			{ t: "sel", k: "border", label: __("Border"), half: 1, opts: [["", __("None")], ["box", __("Box")], ["top", __("Top")], ["bottom", __("Bottom")], ["left", __("Left bar")]] },
			{ t: "html", html: '<div class="row2" style="margin-bottom:6px">' },
			{ t: "check", k: "bold", label: __("Bold") }, { t: "check", k: "italic", label: __("Italic") }, { t: "check", k: "uppercase", label: __("CAPS") },
			{ t: "html", html: "</div>" },
			{ t: "color", k: "color", label: __("Text colour"), def: "#111827" }, { t: "color", k: "bg", label: __("Background"), def: "#ffffff" },
			{ t: "num", k: "padding", label: __("Padding (mm)"), half: 1, ph: "0" }, { t: "num", k: "radius", label: __("Rounded (px)"), half: 1, ph: "0" },
			{ t: "num", k: "margin_top", label: __("Space above (mm)"), half: 1, ph: "0" }, { t: "num", k: "margin_bottom", label: __("Space below (mm)"), half: 1, ph: "4" },
		], b.id + ":s:");
		$w.find(".fpd-chk").css({ display: "inline-flex", marginRight: "10px" });
		$w.find("[data-clear]").on("click", (e) => { this.commit(); delete b.style[e.currentTarget.dataset.clear]; this.style_form($w, b); this.refresh(); });
	},

	cond_form($w, b) {
		b.cond = b.cond || {};
		const draw = () => {
			this.form($w, b.cond, [
				{ t: "field", k: "field", label: __("Field"), empty: __("Always show") },
				...(b.cond.field ? [{ t: "sel", k: "op", label: __("Condition"), opts: [["set", __("has a value")], ["not set", __("is empty")], ["=", __("equals")], ["!=", __("is not")], [">", __("greater than")], ["<", __("less than")], ["in", __("is one of (comma list)")]] }] : []),
				...(b.cond.field && !["set", "not set", undefined, ""].includes(b.cond.op) ? [{ t: "text", k: "value", label: __("Value") }] : []),
				{ t: "html", html: `<div class="fpd-hint">${__("Hidden blocks look faded in the designer and are left out when printing.")}</div>` },
			], b.id + ":c:", (k) => { if (k === "field" && b.cond.field && !b.cond.op) b.cond.op = "set"; if (["field", "op"].includes(k)) draw(); });
		};
		draw();
	},
});

// ================================================================ ACTIONS
Object.assign(PrintDesigner.prototype, {
	save() {
		if (!this.t.template_name) return frappe.show_alert({ message: __("Give the template a name (Page tab)"), indicator: "orange" });
		const $b = this.$root.find('[data-act="save"]').prop("disabled", true);
		return fpdApi("save_template", { data: JSON.stringify(this.payload()) }).then((t) => {
			const was = this.t.name;
			this.t = t;
			this.dirty = false;
			frappe.show_alert({ message: __("Saved {0}", [fpdEsc(t.name)]), indicator: "green" });
			return fpdApi("designer_boot").then((b) => {
				this.boot.templates = b.templates;
				if (was !== t.name) { this.shell(); this.refresh(); } else this.update_buttons();
				if (frappe.boot.fsp && !frappe.boot.fsp.doctypes.includes(t.document_type)) frappe.boot.fsp.doctypes.push(t.document_type);
			});
		}).finally(() => $b.prop("disabled", false));
	},

	pdf() {
		const go = () => {
			const doc = this.t.sample_doc || this.sample.$input.attr("placeholder");
			if (!doc || doc === __("latest document")) return frappe.msgprint(__("Create at least one {0} to preview a PDF.", [__(this.t.document_type)]));
			const q = new URLSearchParams({ doctype: this.t.document_type, name: doc, template: this.t.name });
			window.open("/api/method/fibersoft_print.api.download_pdf?" + q.toString(), "_blank");
		};
		if (this.dirty || !this.t.name) this.save().then(go); else go();
	},

	duplicate() {
		if (!this.t.name) return frappe.show_alert({ message: __("Save first"), indicator: "orange" });
		frappe.prompt({ fieldname: "n", fieldtype: "Data", label: __("New template name"), reqd: 1, default: this.t.name + " (copy)" }, (v) =>
			fpdApi("duplicate_template", { name: this.t.name, new_name: v.n }).then((n) => fpdApi("designer_boot").then((b) => { this.boot.templates = b.templates; this.open(n); })), __("Duplicate"));
	},

	export_json() {
		const data = JSON.stringify({ fibersoft_print: 1, ...this.payload(), name: undefined }, null, 1);
		const a = document.createElement("a");
		a.href = URL.createObjectURL(new Blob([data], { type: "application/json" }));
		a.download = (this.t.template_name || "template").replace(/[^\w-]+/g, "_") + ".json";
		a.click();
	},

	import_json() {
		const inp = $('<input type="file" accept=".json,application/json" style="display:none">').appendTo("body");
		inp.on("change", (e) => {
			const f = e.target.files[0];
			if (!f) return;
			f.text().then((txt) => {
				try {
					const o = JSON.parse(txt);
					if (!Array.isArray(o.layout)) throw new Error("layout");
					this.commit();
					this.t.layout = o.layout;
					this.t.theme = o.theme || {};
					FPD_PAGE_KEYS.filter((k) => !["template_name", "document_type"].includes(k)).forEach((k) => { if (k in o) this.t[k] = o[k]; });
					if (o.document_type && o.document_type !== this.t.document_type) frappe.msgprint(__("This design was made for {0}. Fields that do not exist here will be skipped.", [o.document_type]));
					this.left_tab(this.ltab);
					this.props();
					this.refresh();
				} catch (err) {
					frappe.msgprint(__("This is not a valid design file."));
				}
				inp.remove();
			});
		});
		inp.trigger("click");
	},

	redesign() {
		frappe.prompt({ fieldname: "s", fieldtype: "Select", label: __("Style"), options: this.boot.styles, default: this.t.style in this.boot.presets ? this.t.style : "Modern", reqd: 1 }, (v) =>
			fpdApi("auto_design", { doctype: this.t.document_type, style: v.s }).then((r) => {
				this.commit();
				this.t.layout = r.layout;
				this.t.theme = r.theme;
				this.t.style = v.s;
				Object.assign(this.t, r.page);
				this.sel = null;
				this.left_tab(this.ltab);
				this.props();
				this.refresh();
			}), __("Rebuild the whole layout"), __("Rebuild"));
	},

	remove_template() {
		frappe.confirm(__("Delete {0}? Its print format will also be removed.", [fpdEsc(this.t.name)]), () =>
			fpdApi("delete_template", { name: this.t.name }).then(() => fpdApi("designer_boot").then((b) => { this.boot.templates = b.templates; this.dirty = false; this.welcome(); })));
	},
});
