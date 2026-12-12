"""Synchroniseer de gecontroleerde, tijdelijk zichtbare batterijaanbiedingen.

Hercontroleer prijzen EN netwerkvoorwaarden voor een nieuwe geldigheidsperiode.
De zichtbaarheidstermijn is onze hercontrolegrens, niet de einddatum van de sale.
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
UNTIL = "2026-12-20T00:00:00+01:00"
# Nieuwe kerstpromotie, daadwerkelijk in Daisycon gecontroleerd op 12 december.
# Het hele blok verbergt al op onze eerdere hercontrolegrens UNTIL.
CODE_UNTIL = "2027-01-06T00:00:00+01:00"
# Conservatieve grens vóór de Awin-einddatum van 2 januari 2027.
STREAM_CODE_UNTIL = "2027-01-01T00:00:00+01:00"
# Prijs en voorraad worden eerder opnieuw beoordeeld dan de kooproutes.
PRICE_UNTIL = "2026-12-16T00:00:00+01:00"
RESOURCES = ('<link rel="stylesheet" href="/assets/battery-offers.css">\n'
             '<script defer src="/assets/battery-offers.js"></script>\n')


def render(slug, compact=False):
    def url(partner, placement):
        return escape(affiliates.link(partner, slug, placement), quote=True)

    tag = "h3" if compact else "h2"
    card_tag = "h4" if compact else "h3"
    other = (f'<p class="deal-note">Andere optie: <a href="{url("nextenergy_batterij", "bf2026-nextenergy-alternatief")}" '
             'target="_blank" rel="sponsored nofollow noopener">NextEnergy stekkerbatterij</a>. '
             'De aangeboden terugverdiengarantie heeft contractvoorwaarden, waaronder een dynamisch '
             'stroomcontract bij NextEnergy. Vergelijk ook die contractkosten.</p>') if compact else ""
    return f'''{START}
<section class="battery-deals" id="tijdelijke-batterijprijzen" aria-labelledby="deal-heading" data-offer-until="{UNTIL}" hidden>
  <p class="deal-label">Prijzen en netwerkacties · gecontroleerd op <time datetime="2026-12-12">12 december 2026</time></p>
  <{tag} id="deal-heading">Batterijprijzen en kerstacties vergelijken</{tag}>
  <p>Een lagere aankoopprijs is geen subsidie of garantie op rendement. Kies eerst de passende opslag en aansluiting. Prijzen hieronder zijn inclusief btw; controleer de actuele totaalprijs en levering bij de aanbieder.</p>
  <div class="deal-list">
    <article class="deal-card">
      <{card_tag}>HomeWizard Plug-In Battery</{card_tag}>
      <p class="deal-type">Met stekker · 2,7 kWh</p>
      <div data-offer-until="{PRICE_UNTIL}" hidden>
        <p class="deal-price">€ 1.095</p>
        <p>P1-meter € 24,95: samen € 1.119,95 vóór eventuele extra benodigdheden of verzendkosten. Prijs gecontroleerd op 12 december.</p>
      </div>
      <p>Een geschikte P1-meter is nodig. Controleer de actuele batterijprijs, meter en complete kosten bij HomeWizard.</p>
      <a class="deal-button" href="{url('homewizard', 'bf2026-homewizard')}" target="_blank" rel="sponsored nofollow noopener">Bekijk HomeWizard-prijs →</a>
    </article>
    <article class="deal-card">
      <{card_tag}>Zendure SolarFlow 2400 AC+</{card_tag}>
      <p class="deal-type">Ingebouwde opslag · 2,4 kWh</p>
      <div data-offer-until="{PRICE_UNTIL}" hidden><p class="deal-price">€ 849</p><p>Prijs gecontroleerd op 12 december.</p></div>
      <p>Werkt naast bestaande zonnepanelen. Controleer de meegeleverde meter en de stroomgroep. Uitbreidbaar met passende AB3000L-accu's.</p>
      <p data-offer-until="{CODE_UNTIL}" hidden><strong>Code KQ135 geldt niet voor dit model.</strong></p>
      <a class="deal-button" href="{url('zendure_ac_plus', 'bf2026-zendure-ac-plus')}" target="_blank" rel="sponsored nofollow noopener">Bekijk AC+-prijs en levering →</a>
    </article>
    <article class="deal-card">
      <{card_tag}>Zendure 2400 AC+ + 1× AB3000L</{card_tag}>
      <p class="deal-type">Uitbreidbare AC+-set · 5,28 kWh</p>
      <div data-offer-until="{PRICE_UNTIL}" hidden><p class="deal-price">€ 1.458</p><p>Setprijs gecontroleerd op 12 december.</p></div>
      <p>Selecteer de AC+ met één AB3000L: 2,4 kWh ingebouwd plus 2,88 kWh uitbreiding. Dit is een andere serie dan de 2400 AC met AB3000X.</p>
      <p><strong>Let op levering:</strong> de extra AB3000L-module heeft volgens Zendure een verwachte levertijd van 30–35 dagen.</p>
      <p data-offer-until="{CODE_UNTIL}" hidden>Code KQ135 geldt niet voor deze AC+-set.</p>
      <a class="deal-button" href="{url('zendure_ac_plus_set', 'bf2026-zendure-ac-plus-set')}" target="_blank" rel="sponsored nofollow noopener">Bekijk AC+-set en levering →</a>
    </article>
    <article class="deal-card">
      <{card_tag}>Meer opslag: Zendure Mix-serie</{card_tag}>
      <p class="deal-type">3000 Mix AC+ of 4000 Mix AC+ · 8 kWh</p>
      <p class="deal-price">Bekijk de actuele setprijs</p>
      <p>Grotere opslag voor bestaande zonnepanelen, met maximaal 3 of 4 kW AC-vermogen. Laat de benodigde groep, bekabeling en aansluiting beoordelen voordat u voor dit vermogen kiest.</p>
      <p data-offer-until="{CODE_UNTIL}" hidden><strong>Kerstcode: <code>KQ135</code></strong> — volgens de nieuwe netwerkactie 8% korting op geselecteerde producten. De 2400 AC+ en 2400 Pro zijn uitgesloten. Controleer de gekozen Mix-uitvoering en korting bij afrekenen; we rekenen hier geen vaste setprijs voor.</p>
      <a class="deal-button" href="{url('zendure_mix', 'bf2026-zendure-mix')}" target="_blank" rel="sponsored nofollow noopener">Vergelijk Zendure Mix-modellen →</a>
    </article>
    <article class="deal-card">
      <{card_tag}>EcoFlow STREAM AC 5000</{card_tag}>
      <p class="deal-type">AC-opslag · 5,024 kWh</p>
      <div data-offer-until="{PRICE_UNTIL}" hidden><p class="deal-price">€ 1.399</p><p>Basisuitvoering, prijs gecontroleerd op 12 december. Controleer meter, aansluiting en complete kosten.</p></div>
      <p>EcoFlow markeert dit als nieuw model. De STREAM-code hieronder sluit nieuwe modellen uit; er is daarom geen extra 5% van deze prijs afgetrokken. Dit is geen DELTA-powerstation of vaste PowerOcean-installatie.</p>
      <a class="deal-button" href="{url('ecoflow_stream_ac', 'kerst2026-ecoflow-ac5000')}" target="_blank" rel="sponsored nofollow noopener">Bekijk STREAM AC 5000 en levering →</a>
    </article>
  </div>
  <p class="deal-note" data-offer-until="{STREAM_CODE_UNTIL}" hidden><strong>Ook STREAM vergelijken?</strong> De actieve Awin-code <code>AFFSTREAM5%</code> geeft volgens de campagne 5% korting op de STREAM-serie, behalve op nieuwe modellen. Controleer of uw gekozen uitvoering meedoet en of combineren met andere aanbiedingen mogelijk is; die combinatie is hier niet bevestigd. <a href="{url('ecoflow_stream', 'kerst2026-stream-code')}" target="_blank" rel="sponsored nofollow noopener">Bekijk EcoFlow STREAM en de actuele totaalprijs →</a>. STREAM is geen DELTA-powerstation of vaste PowerOcean-installatie.</p>
  <p class="deal-note" data-offer-until="{PRICE_UNTIL}" hidden><strong>Eneco-stroomklant met zonnepanelen?</strong> Eneco vermeldt de HomeWizard-batterij voor € 995 inclusief verzending en P1-meter, met € 200 klantkorting per batterij (maximaal vier). Het aanbod vereist een Eneco-stroomcontract en eigen zonnepanelen. Vraag de persoonlijke code aan via <a href="https://www.eneco.nl/energieproducten/thuisbatterij-kopen/" target="_blank" rel="noopener">het Eneco-aanbod</a>. Dit is een andere kooproute; stapeling met andere acties en affiliatevergoeding zijn niet bevestigd. Vergelijk bij een overstap ook het energiecontract. Deze stekkerbatterij kan niet meedoen aan Eneco's sturingsdiensten.</p>
  <p class="deal-note"><strong>Controleer levering per onderdeel:</strong> de <a href="https://www.zendure.nl/products/zendure-solarflow-2400-ac-plus" target="_blank" rel="noopener">AC+-productpagina</a> vermeldt voorraad voor de hoofdunit, 7–15 dagen voor de P1-meter en 30–35 dagen voor de AB3000L-module. De actievoorwaarden noemen voor de gratis P1 echter 20–30 dagen. Laat de termijn voor uw gekozen set bevestigen; onderdelen kunnen apart komen en een bestelbare set is niet altijd direct compleet leverbaar.</p>
  <p class="deal-note"><strong>Advertentie:</strong> via deze links kunnen wij bij aankoop een vergoeding ontvangen, zonder meerkosten voor u. Voorraad, prijzen en acties kunnen eerder wijzigen. Cadeaus en eventuele installatiekosten zijn niet in de vergelijking meegerekend.</p>
  <p class="deal-note" data-offer-until="{CODE_UNTIL}" hidden>De kerstpromotie met KQ135 staat in het netwerk als actief t/m 5 januari 2027; de 2400 AC+ en 2400 Pro zijn uitgesloten. Controleer de deelnemende uitvoering en uiteindelijke korting vóór betalen.</p>
  <p class="deal-note">Prijsbronnen: <a href="https://www.homewizard.com/nl/plug-in-battery/" target="_blank" rel="noopener">HomeWizard batterij</a> · <a href="https://www.homewizard.com/nl/shop/wi-fi-p1-meter/" target="_blank" rel="noopener">P1-meter</a> · <a href="https://www.zendure.nl/pages/sale" target="_blank" rel="noopener">Zendure kerstactie</a> · <a href="https://nl.ecoflow.com/products/stream-ac-solar-battery" target="_blank" rel="noopener">STREAM AC 5000</a>. <a href="/thuisbatterijen#batterij-aanbieders">Bekijk ook de verschillen tussen batterijtypen en aanbieders</a>.</p>
{other}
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
        # Houd ook de vroege spronglinks gelijk aan de gecontroleerde periode.
        html = re.sub(r'(<(?:p|a)\b[^>]*data-offer-until=")[^"]*("[^>]*>[^<]*(?:<a href="#tijdelijke-batterijprijzen">|Actuele aanbiedingen))',
                      lambda m: m[1] + UNTIL + m[2], html)
        if html != original:
            path.write_text(html, encoding="utf-8")
            changed += 1
    print(f"Batterijaanbiedingen: {changed} pagina's gewijzigd.")


if __name__ == "__main__":
    main()
