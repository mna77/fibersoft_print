"""Block catalog: what the designer palette shows and each block's defaults."""

CATALOG = [
	# group, type, label, icon, default props
	("Layout", "columns", "Columns", "columns", {"ratio": "1:1", "gap": 6}),
	("Layout", "divider", "Divider", "minus", {"line": "solid", "thickness": 1}),
	("Layout", "spacer", "Spacer", "space", {"height": 6}),
	("Layout", "page_break", "Page break", "break", {}),
	("Document", "header", "Company header", "building", {"layout": "split", "logo": 1, "logo_height": 16, "show_name": 1, "show_address": 1, "show_contact": 1, "show_tax_id": 1, "tagline": ""}),
	("Document", "title", "Document title", "heading", {"text": "", "show_number": 1, "show_date": 1, "show_status": 0, "size": 16}),
	("Document", "party", "Party (Bill to)", "user", {"party_field": "auto", "title": "Bill To", "address_field": "auto", "show_contact": 1, "show_tax_id": 1}),
	("Document", "fields", "Field grid", "grid", {"fields": [], "columns": 2, "label_position": "left", "hide_empty": 1}),
	("Document", "field", "Single field", "field", {"field": "", "label": "", "show_label": 1}),
	("Document", "table", "Items table", "table", {"table": "", "columns": [], "sr": 1, "total_row": 0, "table_style": "", "empty_text": "No rows"}),
	("Document", "totals", "Totals", "sum", {"rows": [], "in_words": 1, "hide_zero": 1, "width": 50, "highlight_last": 1}),
	("Document", "terms", "Terms & conditions", "doc", {"field": "terms", "title": "Terms & Conditions"}),
	("Content", "text", "Text", "text", {"html": "<p>Write anything here. Insert fields like {{ doc.name }}.</p>"}),
	("Content", "bank", "Bank details", "bank", {"html": "<b>Bank details</b><br>Bank: <br>Account title: <br>IBAN: "}),
	("Content", "image", "Image", "image", {"source": "url", "url": "", "field": "", "width": 40, "align": "left"}),
	("Content", "qr", "QR code", "qr", {"content": "doc_url", "field": "", "custom": "", "size": 24, "caption": ""}),
	("Content", "barcode", "Barcode", "barcode", {"field": "name", "height": 12, "show_text": 1}),
	("Content", "signature", "Signatures", "sign", {"labels": ["Prepared by", "Checked by", "Approved by", "Received by"], "show_user": 0}),
	("Content", "stamp", "Status stamp", "stamp", {"mode": "status", "text": "PAID", "color": "", "align": "right"}),
	("Content", "html", "Custom HTML", "code", {"html": "<div>{{ doc.name }}</div>"}),
]

STYLE_KEYS = ("font_size", "bold", "italic", "uppercase", "align", "color", "bg", "border", "border_color", "padding", "margin_top", "margin_bottom", "radius")

DEFAULT_THEME = {
	"font": "Inter", "size": 9, "color": "#111827", "muted": "#6b7280", "primary": "#1d4ed8", "line": "#e5e7eb",
	"table": "lines", "head_bg": "#f3f4f6", "head_color": "#111827", "title_case": "upper", "radius": 4,
}

STYLES = {
	"Classic": {"font": "Georgia", "primary": "#111827", "table": "grid", "head_bg": "#f3f4f6", "head_color": "#111827", "size": 9.5, "title_case": "upper", "radius": 0},
	"Modern": {"font": "Inter", "primary": "#1d4ed8", "table": "zebra", "head_bg": "#1d4ed8", "head_color": "#ffffff", "size": 9, "title_case": "upper", "radius": 4},
	"Minimal": {"font": "Helvetica", "primary": "#111827", "table": "minimal", "head_bg": "#ffffff", "head_color": "#6b7280", "size": 9, "title_case": "normal", "radius": 0},
	"Compact": {"font": "Arial", "primary": "#0f766e", "table": "lines", "head_bg": "#ecfdf5", "head_color": "#065f46", "size": 8, "title_case": "upper", "radius": 2},
	"Thermal": {"font": "Arial", "primary": "#000000", "table": "minimal", "head_bg": "#ffffff", "head_color": "#000000", "size": 8, "title_case": "upper", "radius": 0},
}

FONTS = {
	"Inter": "'Inter', 'Helvetica Neue', Arial, sans-serif",
	"Roboto": "'Roboto', 'Helvetica Neue', Arial, sans-serif",
	"Open Sans": "'Open Sans', 'Helvetica Neue', Arial, sans-serif",
	"Helvetica": "'Helvetica Neue', Helvetica, Arial, sans-serif",
	"Arial": "Arial, Helvetica, sans-serif",
	"Georgia": "Georgia, 'Times New Roman', serif",
	"Times": "'Times New Roman', Times, serif",
	"Courier": "'Courier New', Courier, monospace",
	"Noto Nastaliq Urdu": "'Noto Nastaliq Urdu', 'Jameel Noori Nastaleeq', serif",
}
GOOGLE = {"Inter": "Inter:wght@400;600;700", "Roboto": "Roboto:wght@400;500;700", "Open Sans": "Open+Sans:wght@400;600;700", "Noto Nastaliq Urdu": "Noto+Nastaliq+Urdu:wght@400;700"}

PAPER_MM = {"A4": (210, 297), "A5": (148, 210), "A3": (297, 420), "Letter": (215.9, 279.4), "Legal": (215.9, 355.6), "Thermal 80mm": (80, 297), "Thermal 58mm": (58, 297)}


def catalog():
	return [{"group": g, "type": t, "label": l, "icon": i, "props": p} for g, t, l, i, p in CATALOG]


def defaults(btype):
	for _g, t, _l, _i, p in CATALOG:
		if t == btype:
			return dict(p)
	return {}
