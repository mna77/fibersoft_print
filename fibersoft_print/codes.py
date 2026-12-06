"""Barcodes (Code 128) and QR codes as inline SVG — no extra installs needed."""

import io
from html import escape

W = ("212222 222122 222221 121223 121322 131222 122213 122312 132212 221213 221312 231212 112232 122132 122231 113222 123122 123221 223211 "
	"221132 221231 213212 223112 312131 311222 321122 321221 312212 322112 322211 212123 212321 232121 111323 131123 131321 112313 132113 "
	"132311 211313 231113 231311 112133 112331 132131 113123 113321 133121 313121 211331 231131 213113 213311 213131 311123 311321 331121 "
	"312113 312311 332111 314111 221411 431111 111224 111422 121124 121421 141122 141221 112214 112412 122114 122411 142112 142211 241211 "
	"221114 413111 241112 134111 111242 121142 121241 114212 124112 124211 411212 421112 421211 212141 214121 412121 111143 111341 131141 "
	"114113 114311 411113 411311 113141 114131 311141 411131 211412 211214 211232").split()
STOP = "2331112"
START_B, START_C, CODE_B, CODE_C = 104, 105, 100, 99


def _codes(text):
	"""Code set B for text, code set C for long digit runs (shorter bars)."""
	out = []
	i, n = 0, len(text)
	cur = None
	while i < n:
		run = 0
		while i + run < n and text[i + run].isdigit():
			run += 1
		if run >= 4 or (run >= 2 and run == n - i and cur == "C"):
			run -= run % 2
			if cur != "C":
				out.append(START_C if cur is None else CODE_C)
				cur = "C"
			for k in range(i, i + run, 2):
				out.append(int(text[k : k + 2]))
			i += run
			continue
		ch = text[i]
		o = ord(ch)
		if not 32 <= o <= 126:
			ch, o = "?", 63
		if cur != "B":
			out.append(START_B if cur is None else CODE_B)
			cur = "B"
		out.append(o - 32)
		i += 1
	chk = out[0]
	for pos, v in enumerate(out[1:], 1):
		chk += pos * v
	out.append(chk % 103)
	return out


def code128_modules(text):
	"""-> list of (is_bar, width) for the whole symbol."""
	pattern = "".join(W[c] for c in _codes(text or " ")) + STOP
	return [(i % 2 == 0, int(w)) for i, w in enumerate(pattern)]


def code128_svg(text, height_mm=12, show_text=True, module_mm=0.33):
	mods = code128_modules(text)
	total = sum(w for _b, w in mods) + 20  # quiet zones
	x = 10
	rects = []
	for bar, w in mods:
		if bar:
			rects.append(f'<rect x="{x}" y="0" width="{w}" height="100"/>')
		x += w
	txt = f'<div style="font-size:8pt;letter-spacing:1px;text-align:center;font-family:monospace">{escape(text)}</div>' if show_text else ""
	width = total * module_mm
	return (f'<div class="fsp-code" style="display:inline-block;width:{width:.1f}mm"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} 100" '
		f'preserveAspectRatio="none" style="width:{width:.1f}mm;height:{height_mm}mm;display:block" fill="#000">{"".join(rects)}</svg>{txt}</div>')


def qr_svg(text, size_mm=24):
	try:
		import pyqrcode

		q = pyqrcode.create(text or " ", error="M")
		buf = io.BytesIO()
		q.svg(buf, scale=1, quiet_zone=2, omithw=True, xmldecl=False, svgns=True, background="#fff")
		svg = buf.getvalue().decode()
		svg = svg.replace("<svg ", f'<svg style="width:{size_mm}mm;height:{size_mm}mm;display:block" ', 1)
		return f'<div class="fsp-code" style="display:inline-block">{svg}</div>'
	except Exception:
		return f'<div class="fsp-code" style="width:{size_mm}mm;height:{size_mm}mm;border:1px dashed #999;font-size:7pt">QR</div>'
