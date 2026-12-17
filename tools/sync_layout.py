"""Synchroniseer de vaste navigatie en voettekst in de statische HTML en artikeltemplate."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CSS = '<link rel="stylesheet" href="/assets/wegwijzer.css">'
NAV = (
    ("/nieuws", "Nieuws"), ("/regelgeving", "Regelgeving"),
    ("/thuisbatterijen", "Thuisbatterijen"), ("/subsidies", "Subsidies"),
    ("/contracten", "Contracten"), ("/terugleverkosten", "Terugleverkosten"),
    ("/faq", "FAQ"),
)
SECTIONS = {
    "btw-thuisbatterij-2027": "/subsidies",
    "energiecontract-zonder-terugleverkosten-2027": "/contracten",
    "zonnepanelen-offerte-2027": "/regelgeving",
    "2026-04-28-subsidie-thuisbatterij-2027-overzicht": "/subsidies",
}
WORDMARK = 'Salderings<span>Update</span>'
FOOTER = f'''<footer>
  <div class="footer-inner">
    <a class="footer-logo" href="/">{WORDMARK}.nl</a>
    <nav class="footer-links" aria-label="Over deze website">
      <a href="/#calculator">Rekentool</a>
      <a href="/over-ons">Over ons</a>
      <a href="/privacy">Privacy en advertenties</a>
      <a href="mailto:info@salderingsupdate.nl">Contact</a>
    </nav>
    <p class="footer-text">De berekeningen zijn indicaties. Vraag uw installateur of energieleverancier om advies voor uw situatie.</p>
  </div>
</footer>'''


def section(path, html):
    if path.name == "artikel.html":
        return "{{ category_url }}"
    if path.stem in SECTIONS:
        return SECTIONS[path.stem]
    if path.parent.name == "articles":
        crumbs = re.search(r'<nav class="crumbs".*?</nav>', html, re.S)
        if crumbs:
            for href, _ in NAV:
                if f'href="{href}"' in crumbs[0]:
                    return href
        return "/nieuws"
    return "/" + path.stem


def header(active=""):
    items = []
    for path, label in NAV:
        mark = ' class="active" aria-current="true"'
        if active == "{{ category_url }}":
            mark = "{% if category_url == '" + path + "' %}" + mark + "{% endif %}"
        elif path != active:
            mark = ""
        items.append(f'    <a href="{path}"{mark}>{label}</a>')
    links = "\n".join(items)
    return f'''<a href="#hoofdinhoud" class="skip-main">Direct naar de inhoud</a>
<header class="masthead">
  <div class="masthead-inner">
    <div class="masthead-date" id="today-date"></div>
    <script>
      document.getElementById('today-date').textContent = new Date().toLocaleDateString('nl-NL', {{
        weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Amsterdam'
      }});
    </script>
    <div class="masthead-logo">
      <a href="/" class="logo-wordmark">{WORDMARK}</a>
      <span class="logo-tagline">Nieuws en advies over zonnestroom</span>
    </div>
  </div>
</header>
<nav class="nav-bar" aria-label="Hoofdnavigatie">
  <div class="nav-inner">
{links}
  </div>
</nav>'''


def with_target(body):
    if 'id="hoofdinhoud"' in body:
        return body
    if '<div class="cat-hero' in body:
        return body.replace('<div class="cat-hero', '<div id="hoofdinhoud" tabindex="-1" class="cat-hero', 1)
    if '<main' in body:
        return body.replace('<main', '<main id="hoofdinhoud"', 1)
    raise ValueError("Geen bestemming gevonden voor de navigatielink")


def render(path, html):
    start = html.index('<a href="#hoofdinhoud" class="skip-main">')
    end = html.index("</nav>", html.index('<nav class="nav-bar"', start)) + len("</nav>")
    foot = html.index("<footer>", end)
    after = html.index("</footer>", foot) + len("</footer>")
    before = html[:start]
    if CSS not in before:
        before = before.replace("</head>", CSS + "\n</head>", 1)
    body = with_target(html[end:foot].strip("\n").rstrip())
    return (before + header(section(path, html)) + "\n\n" + body +
            "\n\n" + FOOTER + html[after:])


def pages():
    return sorted([*ROOT.glob("*.html"), *ROOT.glob("articles/*.html")])


if __name__ == "__main__":
    changed = 0
    for page in pages():
        original = page.read_text(encoding="utf-8")
        new = render(page, original)
        if new != original:
            page.write_text(new, encoding="utf-8")
            changed += 1
    print(f"Huisstijl bijgewerkt in {changed} bestanden.")
