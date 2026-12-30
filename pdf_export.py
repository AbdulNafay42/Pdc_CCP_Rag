"""Turn the chat history into a PDF."""
import re
from html import unescape
from datetime import date

import markdown
from fpdf import FPDF

import config

FONTS = config.ROOT / "fonts"
SYMBOLS = {
    "times": "×", "cdot": "·", "approx": "≈", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥",
    "neq": "≠", "to": "→", "rightarrow": "→", "Rightarrow": "⇒", "infty": "∞", "sum": "Σ",
    "Theta": "Θ", "Omega": "Ω", "alpha": "α", "ldots": "...", "dots": "...", "pm": "±",
}


def _plain_math(tex):
    """LaTeX is not rendered in the PDF, so rewrite it as readable text."""
    tex = re.sub(r"\\(?:text|mathrm|mathbf|operatorname)\s*\{([^{}]*)\}", r"\1", tex)
    tex = tex.replace("_{2}", "₂").replace("_2", "₂")
    fraction = re.compile(r"\\[dt]?frac\s*\{((?:[^{}]|\{[^{}]*\})*)\}\s*\{((?:[^{}]|\{[^{}]*\})*)\}")
    while fraction.search(tex):
        tex = fraction.sub(r"(\1) / (\2)", tex)
    tex = re.sub(r"\\(?:left|right|bigl|bigr|Bigl|Bigr|big|Big)(?![a-zA-Z])", "", tex)
    tex = re.sub(r"\\([a-zA-Z]+)", lambda m: SYMBOLS.get(m[1], m[1]), tex)
    tex = re.sub(r"\\[,;:! ]", " ", tex).replace("\\%", "%")
    return tex.replace("{", "").replace("}", "")


def _to_html(text):
    text = re.sub(r"\$\$(.+?)\$\$", lambda m: f"\n\n{_plain_math(m[1])}\n\n", text, flags=re.S)
    text = re.sub(r"\$(?=\S)([^$\n]+?)(?<=\S)\$", lambda m: _plain_math(m[1]), text)
    text = text.replace("<", "&lt;").replace("\u2011", "-")
    html = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    # The built-in code font lacks most symbols, so code is printed in the body font.
    html = re.sub(r"<pre><code[^>]*>(.*?)</code></pre>",
                  lambda m: "<p>" + m[1].strip().replace("\n", "<br>") + "</p>", html, flags=re.S)
    return re.sub(r"</?code>", "", html).replace("&amp;lt;", "&lt;")


def _write_answer(pdf, text):
    """Write one answer. Tables are drawn separately so they get borders and even text."""
    parts = re.split(r"(<table>.*?</table>)", _to_html(text), flags=re.S)
    for part in parts:
        pdf.set_font("DejaVu", "", 10)
        pdf.set_text_color(30, 30, 30)
        if not part.startswith("<table>"):
            if part.strip():
                pdf.write_html(part, font_family="DejaVu")
            continue
        rows = [
            [unescape(re.sub(r"<[^>]+>", "", cell))
             for cell in re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", row, flags=re.S)]
            for row in re.findall(r"<tr>(.*?)</tr>", part, flags=re.S)
        ]
        # Wider columns for longer text, within limits.
        widths = [min(max(len(row[i]) for row in rows), 40) + 6 for i in range(len(rows[0]))]
        pdf.ln(2)
        pdf.set_font("DejaVu", "", 8.5)
        with pdf.table(col_widths=widths, text_align="LEFT", line_height=4.5, padding=1) as table:
            for row in rows:
                table.row(row)
        pdf.ln(2)


def chat_to_pdf(messages):
    """messages is the chat history kept by app.py. Returns the PDF as bytes."""
    pdf = FPDF()
    pdf.add_font("DejaVu", "", FONTS / "DejaVuSans.ttf")
    pdf.add_font("DejaVu", "B", FONTS / "DejaVuSans-Bold.ttf")
    pdf.add_font("DejaVu", "I", FONTS / "DejaVuSans-Oblique.ttf")
    pdf.add_font("DejaVu", "BI", FONTS / "DejaVuSans-BoldOblique.ttf")
    pdf.add_page()

    def line(text, style="", size=10, colour=(30, 30, 30), height=6):
        pdf.set_font("DejaVu", style, size)
        pdf.set_text_color(*colour)
        pdf.multi_cell(0, height, text, new_x="LMARGIN", new_y="NEXT")

    line("PDC Study Assistant", "B", 18, height=10)
    line(f"{config.TOPIC} · chat saved on {date.today():%d %B %Y}", size=9, colour=(110, 110, 110))
    pdf.ln(4)

    for message in messages:
        if message["role"] == "user":
            line(f"Q: {message['content']}", "B", 11, (80, 60, 190))
            pdf.ln(1)
            continue
        try:
            _write_answer(pdf, message["content"])
        except Exception:
            # Unusual formatting must not break the download.
            line(message["content"])
        pdf.ln(2)
        if message.get("passages"):
            sources = "\n".join(
                f"[{i}] {p['source']}, {p['location']}"
                for i, p in enumerate(message["passages"], 1)
            )
            line("Sources", "B", 9, (110, 110, 110), 5)
            line(sources, size=8, colour=(110, 110, 110), height=4.5)
        pdf.ln(5)

    return bytes(pdf.output())
