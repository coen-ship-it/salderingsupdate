"""Houd de modelvergelijking beschikbaar, ook zonder actuele prijs of actie.

Verleng de termijnen pas na controle van prijzen en netwerkvoorwaarden.
"""
from html import escape
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import affiliates

ROOT = Path(__file__).resolve().parent.parent
START = "<!-- battery-offers:start -->"
END = "<!-- battery-offers:end -->"
# Gecontroleerd op 28 december. Prijsgrens is onze hercontrole, geen actie-einddatum.
PRICE_UNTIL = "2027-01-01T00:00:00+01:00"
CODE_UNTIL = "2027-01-06T00:00:00+01:00"
SPECIAL_UNTIL = "2026-12-31T00:00:00+01:00"
STREAM_CODE_UNTIL = "2027-12-31T00:00:00+01:00"
RESOURCES = ('<link rel="stylesheet" href="/assets/battery-offers.css">\n'
             '<script defer src="/assets/battery-offers.js"></script>\n')


def render(slug, compact=False):
    def url(partner, placement):
        return escape(affiliates.link(partner, slug, placement), quote=True)

    def price(text):
        return f'<span data-offer-until="{PRICE_UNTIL}" hidden>{text}</span>'

    tag = "h3" if compact else "h2"
    card_tag = "h4" if compact else "h3"
    subsidy = "#flevoland" if compact else "/articles/2026-04-28-subsidie-thuisbatterij-2027-overzicht#flevoland"

    def card(model, wh, kind, description, amount, partner, placement, button):
        capacity = f"{wh / 1000:g}".replace(".", ",")
        pricing = "Prijs per uitvoering"
        if amount:
            euros = f"{amount:,}".replace(",", ".")
            unit = round(amount * 1000 / wh)
            pricing = price(f'€ {euros}<small>ca. € {unit} per kWh</small>')
        return f'''    <article class="deal-card" data-storage-wh="{wh}">
      <div>
        <p class="deal-type">{capacity} kWh · {kind}</p>
        <{card_tag}>{model}</{card_tag}>
        <p>{description}</p>
      </div>
      <div class="deal-action">
        <p class="deal-price">{pricing}</p>
        <a class="deal-button" href="{url(partner, placement)}" target="_blank" rel="sponsored nofollow noopener">{button} ↗</a>
      </div>
    </article>'''

    models = [
        card("Zendure SolarFlow 2400 AC+", 2400, "Uitbreidbaar",
             "De hoofdunit bevat de opslag. Kies bij de aanbieder ‘Alleen hoofdunit’ voor deze capaciteit. Controleer of de meegeleverde P1-meter past.",
             849, "zendure_ac_plus", "bf2026-zendure-ac-plus", "Bekijk AC+"),
        card("HomeWizard Plug-In Battery", 2700, "Met stekker",
             "Een geschikte meter is nodig. " + price("Met een losse P1-meter van € 24,95 betaalt u samen € 1.119,95 vóór verzendkosten. ") +
             'Heeft u zonnepanelen en is uw stroomcontract bij Eneco al ingegaan? Bekijk <a href="https://www.eneco.nl/energieproducten/thuisbatterij-kopen/">het Eneco-aanbod</a>' +
             price(" van € 929 per batterij met gratis P1-meter en verzending (maximaal vier batterijen, eenmalig aan te vragen)") + ".",
             1095, "homewizard", "bf2026-homewizard", "Bekijk HomeWizard"),
        card("EcoFlow STREAM AC 5000", 5024, "AC-opslag",
             "Kies de basisuitvoering zonder uitbreidingsaccu. Controleer de kosten van de meter en aansluiting." +
             price(" EcoFlow markeert dit model als nieuw. Reken daarom zonder kortingscode."),
             1499, "ecoflow_stream_ac", "kerst2026-ecoflow-ac5000", "Bekijk AC 5000"),
        card("Zendure AC+ met één AB3000L", 5280, "Set met uitbreiding",
             "Kies de 2400 AC+ van 2,4 kWh én de module van 2,88 kWh. Vraag wanneer de hele set en meter geleverd worden. " +
             price("Zendure noemt 30–35 dagen voor de extra module. De setprijs alleen is te laag voor de subsidie in Flevoland."),
             1458, "zendure_ac_plus_set", "bf2026-zendure-ac-plus-set", "Bekijk de AC+-set"),
        card("Zendure SolarFlow Mix", 8000, "Meerdere uitvoeringen",
             "Beide AC+-modellen hebben 8 kWh opslag. De 3000 Mix levert 3 kW en de 4000 Mix 4 kW. Laat vóór het bestellen bepalen welke aansluiting nodig is en wat installatie kost.",
             None, "zendure_mix", "bf2026-zendure-mix", "Bekijk Mix"),
    ]
    rows = "\n".join(models)
    other = ('<p class="deal-note">Ook met stekker · <a href="https://www.nextenergy.nl/smart-home/plug-in-batterij-kopen">'
             'NextEnergy 2,1 kWh met P1-meter</a> (rechtstreekse link). De terugverdiengarantie vraagt onder meer '
             'een dynamisch stroomcontract bij NextEnergy. Vergelijk ook die contractkosten.</p>') if compact else ""
    return f'''{START}
<section class="battery-deals" id="tijdelijke-batterijprijzen" aria-labelledby="deal-heading">
  <{tag} id="deal-heading">Vijf thuisbatterijen naast elkaar</{tag}>
  <p>Levert u overdag 6 kWh terug en verbruikt u daarna 3 kWh? Dan kunt u die avond hooguit 3 kWh uit een batterij benutten. Bekijk dit voor meerdere dagen en seizoenen.</p>
  <p class="deal-note"><strong>Advertentie:</strong> via de knoppen naar Zendure, HomeWizard en EcoFlow kunnen wij een vergoeding krijgen bij aankoop. U betaalt daarvoor niets extra. De modellen staan op volgorde van opslagcapaciteit.</p>
  <p class="deal-label" data-offer-until="{PRICE_UNTIL}" hidden>Prijzen inclusief btw op <time datetime="2026-12-16">28 december 2026</time>. Controleer de totaalprijs inclusief accessoires, installatie en levering bij de aanbieder.</p>
  <div class="deal-filters" role="group" aria-label="Filter op opslagcapaciteit" hidden>
    <button type="button" data-capacity="all" aria-pressed="true">Alle modellen</button>
    <button type="button" data-capacity="small" aria-pressed="false">Tot 3 kWh</button>
    <button type="button" data-capacity="large" aria-pressed="false">Vanaf 5 kWh</button>
    <span role="status"></span>
  </div>
  <div class="deal-list">
{rows}
  </div>
  <p class="deal-note" data-offer-until="{CODE_UNTIL}" hidden><strong>Zendure</strong> · Code <code>KQ135</code> geeft t/m 5 januari 2027 8% korting op geselecteerde producten. De 2400 AC+ en 2400 Pro zijn uitgesloten. Controleer uw uitvoering bij het afrekenen.</p>
  <p class="deal-note" data-offer-until="{SPECIAL_UNTIL}" hidden><strong>EcoFlow</strong> · Probeer eerst <code>AFFSPECIAL8</code> voor 8% korting op bestaande producten. De actie loopt tot 31 december 2026. Nieuwe producten zijn uitgesloten. Vergelijk de eindprijs per code.</p>
  <p class="deal-note" data-offer-until="{STREAM_CODE_UNTIL}" hidden><strong>EcoFlow</strong> · Code <code>AFFSTREAM5%</code> geeft 5% korting op deelnemende modellen uit de <a href="{url('ecoflow_stream', 'kerst2026-stream-code')}" target="_blank" rel="sponsored nofollow noopener">STREAM-serie (advertentie)</a>. Nieuwe modellen zijn uitgesloten. Controleer de korting bij het afrekenen.</p>
{other}
  <p class="deal-note">In Flevoland tellen zowel de totale opslag als de kosten exclusief btw. <a href="{subsidy}">Controleer uw offerte met de subsidiecheck</a>.</p>
  <p class="deal-note" data-offer-until="{PRICE_UNTIL}" hidden>Prijsbronnen · <a href="https://www.homewizard.com/nl/plug-in-battery/">HomeWizard</a> · <a href="https://www.homewizard.com/nl/shop/wi-fi-p1-meter/">P1-meter</a> · <a href="https://www.zendure.nl/products/zendure-solarflow-2400-ac-plus">Zendure AC+</a> · <a href="https://www.zendure.nl/pages/sale">Zendure actie</a> · <a href="https://nl.ecoflow.com/products/stream-ac-solar-battery">EcoFlow</a></p>
  <p class="deal-note"><a href="/thuisbatterijen#batterij-aanbieders">Bekijk de verschillen in aansluiting en benodigdheden →</a></p>
</section>
{END}'''


def main():
    pages = [
        (ROOT / "thuisbatterijen.html", "thuisbatterijen", False),
        (ROOT / "articles/2026-04-28-subsidie-thuisbatterij-2027-overzicht.html",
         "subsidie-thuisbatterij-2027-overzicht", True),
    ]
    changed = 0
    for path, slug, compact in pages:
        original = path.read_text(encoding="utf-8")
        html = original
        block = render(slug, compact)
        if START in html:
            html = re.sub(re.escape(START) + r".*?" + re.escape(END),
                          lambda _: block, html, count=1, flags=re.S)
        elif compact:
            html, count = re.subn(r'<aside class="affiliate-block" data-intent="batterij_kopen">.*?</aside>',
                                 lambda _: block, html, count=1, flags=re.S)
            if count != 1:
                raise ValueError(f"Batterijblok ontbreekt: {path}")
        else:
            marker = '<section class="battery-guide" id="batterij-aanbieders"'
            if marker not in html:
                raise ValueError(f"Vergelijking ontbreekt: {path}")
            html = html.replace(marker, block + "\n      " + marker, 1)
        if RESOURCES not in html:
            html = html.replace("</head>", RESOURCES + "</head>", 1)
        if html != original:
            path.write_text(html, encoding="utf-8")
            changed += 1
    print(f"Batterijaanbiedingen: {changed} pagina's gewijzigd.")


if __name__ == "__main__":
    main()
