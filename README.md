# Fibersoft Print Studio

A smart print designer for Fibersoft ERP. Design invoices, quotations, delivery notes or any other document with drag and drop, see your real data live, and print with one click.

## What you get

### 1. Print Designer (`/app/smart-print-designer`)
- **Start in seconds**: choose a document type and a style (Classic, Modern, Minimal, Compact, Thermal or Blank). **Auto design** builds a complete layout for you. It finds the customer/supplier, address, dates, items table, taxes, totals and terms automatically.
- **Drag & drop blocks**: Company header · Document title · Party (Bill To) · Field grid · Single field · Items table · Totals · Terms · Text · Bank details · Image · QR code · Barcode · Signatures · Status stamp · Custom HTML · Columns · Divider · Spacer · Page break.
- **Live preview with a real document**: pick any document in "Preview with". What you see is what prints.
- **Block settings**:
  - **Content**: pick fields, set headings, and choose table columns. Table columns can be dragged to reorder, and each has its width, alignment and an optional second line (e.g. description under the item name).
  - **Totals**: choose the rows, amount in words and a highlighted grand total.
  - **Style**: font size, bold/italic/caps, alignment, colours, border, padding and spacing.
  - **Show when**: show a block only when a condition is true (e.g. *status = Paid*, *discount > 0*), or hide it when a field is empty. Hidden blocks look faded in the designer.
  - **Linked fields**: use `customer.tax_id` or `item_code.brand` to print data from a linked record.
- **Theme**: style presets, font, base size, accent and text colours, table style (grid, lines, striped, minimal, boxed) and title case.
- **Page**: A4, A5, A3, Letter, Legal, Thermal 80/58 mm or a custom size. Also orientation, margins, copy labels, watermark, page numbers and footer text.
- **Comfort**: undo/redo, keyboard shortcuts (Del, Ctrl+D, Alt+↑/↓, Ctrl+Z/Y, Ctrl+S), zoom / fit to width, layers outline, duplicate, export/import JSON, and rebuild with auto design.

### 2. Smart features when printing
- **Copies**: Original / Duplicate / Triplicate labels, one page each, and you can tick which copies to print.
- **Automatic watermark**: DRAFT for drafts and CANCELLED for cancelled documents, or your own text.
- **Status stamp**: PAID, UNPAID, OVERDUE or DRAFT, worked out from the document.
- **Reprint label**: optionally prints DUPLICATE once a document has been printed before.
- **Long tables** repeat their header on every page and never split a row. Page numbers show as "Page 2 of 3".
- **Rules**: e.g. "use template X when Company = Y". A default template can be set per document type.
- **Print log**: shows who printed what and when ("Printed 3 times · last by …").
- **QR and barcodes** are built in, with no extra installs.

### 3. Printing everywhere
- **Smart Print** button on every form that has a template. It opens a dialog with the template choice, copies, watermark, a live preview, Print, Download PDF, Email and Edit design.
- **Bulk print** from any list: select documents, then Actions → Smart Print, and you get one combined PDF.
- Every template is also saved as a normal **print format**, so the standard Print menu, Email attachments, the WhatsApp app and PDF downloads all use your design automatically.

## Install

```bash
cd /cloudclusters/erpnext/frappe-bench
bench get-app https://github.com/mna77/fibersoft_print
bench --site default install-app fibersoft_print
bench build --app fibersoft_print
bench --site default migrate
bench restart
```

Ready-made templates are created for Sales Invoice, Quotation, Sales Order, Delivery Note and Purchase Order. Open them in the designer and adjust.

**Roles:** give your designers the **Print Designer** role. Everyone who can read a document can print it with the templates.

**PDF note:** PDFs use the server's wkhtmltopdf. Use the "with patched qt" build (0.12.6.1), which is the normal setup. Fonts must be installed on the server: Inter, Roboto and Open Sans fall back to Arial/Helvetica if they are missing.

## Settings
**Smart Print Settings** controls:
- the form button and bulk print on/off
- the print log
- the default paper and style
- the watermark texts (DRAFT / CANCELLED / PAID / DUPLICATE) and opacity.

## Tests
```bash
bench --site <site> execute fibersoft_print.tests.check.run     # 98 checks
python fibersoft_print/tests/http_check.py http://<site>:8000 <admin-password>   # 17 HTTP checks
```

## Uninstall
`bench --site default uninstall-app fibersoft_print` removes the app, its print formats and the default print format settings it made.
