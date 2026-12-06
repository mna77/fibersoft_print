"""HTTP checks: python http_check.py http://site:8000 admin-password"""

import json
import sys

import requests

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://test.local:8000"
PWD = sys.argv[2] if len(sys.argv) > 2 else "admin"
USER, UPWD = "fs.print.user@example.com", "Print#2026pass"
R = []


def ok(n, c, i=""):
	c = bool(c)
	R.append(c)
	print(("PASS " if c else "FAIL ") + n + ("" if c else f" -> {str(i)[:300]}"))


def session(user, pwd):
	s = requests.Session()
	s.trust_env = False
	r = s.post(f"{BASE}/api/method/login", json={"usr": user, "pwd": pwd})
	assert r.ok, r.text
	html = s.get(f"{BASE}/app").text
	s.csrf = html.split('csrf_token = "')[1].split('"')[0]
	s.headers["X-Frappe-CSRF-Token"] = s.csrf
	return s


def call(s, m, method="post", **a):
	fn = s.post if method == "post" else s.get
	kw = {"data": a} if method == "post" else {"params": a}
	r = fn(f"{BASE}/api/method/fibersoft_print.api.{m}", **kw)
	try:
		return r.status_code, r.json().get("message"), r
	except Exception:
		return r.status_code, None, r


a = session("Administrator", PWD)
sis = a.get(f"{BASE}/api/resource/Sales Invoice", params={"fields": json.dumps(["name", "docstatus"]), "limit_page_length": 20}).json()["data"]
sub = next(x["name"] for x in sis if x["docstatus"] == 1)
st, b, _ = call(a, "designer_boot")
ok("designer boot", st == 200 and len(b["catalog"]) >= 18 and "Sales Invoice - Smart" in [t["name"] for t in b["templates"]])
st, pv, _ = call(a, "preview", template=json.dumps({"document_type": "Sales Invoice", "layout": [{"id": "a1", "type": "title", "props": {}}], "theme": {}}), docname=sub, design=1)
ok("preview", st == 200 and 'data-bid="a1"' in pv["html"])
st, ad, _ = call(a, "auto_design", doctype="Delivery Note", style="Compact")
ok("auto design", st == 200 and len(ad["layout"]) >= 5)
r = a.get(f"{BASE}/api/method/fibersoft_print.api.download_pdf", params={"doctype": "Sales Invoice", "name": sub, "template": "Sales Invoice - Smart", "copies": json.dumps(["Original", "Duplicate"])})
ok("pdf download", r.status_code == 200 and r.content[:4] == b"%PDF" and "pdf" in r.headers.get("Content-Type", ""), (r.status_code, r.text[:200]))
r = a.post(f"{BASE}/api/method/fibersoft_print.api.bulk_pdf", data={"doctype": "Sales Invoice", "names": json.dumps([x["name"] for x in sis]), "template": "Sales Invoice - Smart", "csrf_token": a.csrf},
	headers={"X-Frappe-CSRF-Token": ""})
ok("bulk pdf via form post", r.status_code == 200 and r.content[:4] == b"%PDF", (r.status_code, r.text[:200]))
st, po, _ = call(a, "print_options", method="get", doctype="Sales Invoice", name=sub)
ok("print options", st == 200 and po["templates"] and po["printed"] >= 1)
st, h, _ = call(a, "print_html", doctype="Sales Invoice", name=sub)
ok("print html (auto template)", st == 200 and "fsp-doc" in h)
r = a.get(f"{BASE}/app/smart-print-designer")
ok("designer page loads", r.status_code == 200)
r = a.get(f"{BASE}/assets/fibersoft_print/js/smart_print.js")
ok("form script served", r.status_code == 200 and "Smart Print" in r.text)
r = a.get(f"{BASE}/printview", params={"doctype": "Sales Invoice", "name": sub, "format": "Sales Invoice - Smart", "no_letterhead": 1})
ok("standard print view uses design", r.status_code == 200 and "fsp-doc" in r.text)
r = a.get(f"{BASE}/api/method/frappe.utils.print_format.download_pdf", params={"doctype": "Sales Invoice", "name": sub, "format": "Sales Invoice - Smart", "no_letterhead": 1})
ok("standard PDF download uses design", r.status_code == 200 and r.content[:4] == b"%PDF")

# user without designer role
if not a.get(f"{BASE}/api/resource/User/{USER}").ok:
	a.post(f"{BASE}/api/resource/User", json={"email": USER, "first_name": "Bilal", "send_welcome_email": 0, "new_password": UPWD, "roles": [{"role": "Accounts User"}]})
else:
	a.put(f"{BASE}/api/resource/User/{USER}", json={"new_password": UPWD})
u = session(USER, UPWD)
st, _, _ = call(u, "designer_boot")
ok("user cannot open designer", st == 403)
st, _, _ = call(u, "save_template", data=json.dumps({"template_name": "Hack", "document_type": "Sales Invoice", "layout": []}))
ok("user cannot save templates", st == 403)
st, po, _ = call(u, "print_options", method="get", doctype="Sales Invoice", name=sub)
ok("user can print", st == 200 and po["templates"] and not po["designer"])
r = u.get(f"{BASE}/api/method/fibersoft_print.api.download_pdf", params={"doctype": "Sales Invoice", "name": sub})
ok("user pdf", r.status_code == 200 and r.content[:4] == b"%PDF")
st, _, _ = call(u, "print_html", doctype="ToDo", name="x")
ok("no template / no doc refused", st in (403, 404, 417))
g = requests.Session()
g.trust_env = False
r = g.get(f"{BASE}/api/method/fibersoft_print.api.download_pdf", params={"doctype": "Sales Invoice", "name": sub})
ok("guest refused", r.status_code in (401, 403))
print(f"\nRESULT: {sum(R)}/{len(R)} passed")
