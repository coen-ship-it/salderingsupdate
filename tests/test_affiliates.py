import unittest
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

import affiliates
from tools.upgrade_affiliate_links import rewrite_links


class AffiliateLinksTest(unittest.TestCase):
    def test_expired_coupon_copy_does_not_hide_buy_routes_or_disclosure(self):
        from html.parser import HTMLParser
        from tools.sync_battery_offers import render, CODE_UNTIL, STREAM_CODE_UNTIL, PRICE_UNTIL, SPECIAL_UNTIL

        class ExpiryParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.stack = []
                self.coupons = []
                self.stream_coupons = []
                self.special = []
                self.prices = []
                self.buttons = []
                self.disclosure = []

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag not in {'br', 'img', 'input', 'hr', 'meta', 'link'}:
                    self.stack.append((tag, attrs))
                if 'deal-button' in attrs.get('class', ''):
                    self.buttons.append(self.expiries())

            def handle_endtag(self, tag):
                if self.stack and self.stack[-1][0] == tag:
                    self.stack.pop()

            def expiries(self):
                return [a['data-offer-until'] for _, a in self.stack if 'data-offer-until' in a]

            def handle_data(self, data):
                if 'KQ135' in data:
                    self.coupons.append(self.expiries())
                if 'AFFSPECIAL8' in data:
                    self.special.append(self.expiries())
                if 'AFFSTREAM5%' in data:
                    self.stream_coupons.append(self.expiries())
                if '€' in data:
                    self.prices.append(self.expiries())
                if 'Advertentie:' in data:
                    self.disclosure.append(self.expiries())

        for compact in (False, True):
            parser = ExpiryParser()
            parser.feed(render('thuisbatterijen', compact))
            self.assertEqual(parser.coupons, [[CODE_UNTIL]])
            self.assertEqual(parser.stream_coupons, [[STREAM_CODE_UNTIL]])
            self.assertEqual(parser.special, [[SPECIAL_UNTIL]])
            self.assertEqual(parser.buttons, [[]] * 5)
            self.assertEqual(parser.disclosure, [[]])
            self.assertGreaterEqual(len(parser.prices), 6)
            for expiries in parser.prices:
                self.assertEqual(expiries, [PRICE_UNTIL])

    def test_nextenergy_uses_direct_links_only(self):
        for page in ("thuisbatterijen.html", "articles/2026-04-28-subsidie-thuisbatterij-2027-overzicht.html"):
            html = (Path(__file__).resolve().parents[1] / page).read_text(encoding="utf-8")
            self.assertIn('href="https://www.nextenergy.nl/smart-home/plug-in-batterij-kopen"', html)
            self.assertNotIn("partners.nextenergy.nl", html)
            self.assertNotIn("si=17689", html)

    def test_battery_links_keep_product_variants_and_tracking_after_promotion(self):
        from tools.sync_battery_offers import render
        from tools.sync_affiliate_tracking import config
        import re
        from html import unescape
        expected = {
            "bf2026-zendure-ac-plus": "products/zendure-solarflow-2400-ac-plus?variant=48055928717567",
            "bf2026-zendure-ac-plus-set": "products/zendure-solarflow-2400-ac-plus?variant=48055928520959",
            "bf2026-zendure-mix": "products/solarflow-mix-series",
        }
        for slug in ("thuisbatterijen", "subsidie-thuisbatterij-2027-overzicht"):
            html = render(slug)
            found = set()
            for href in re.findall(r'href="([^"]+)"', html):
                url = urlsplit(unescape(href))
                if url.netloc != "glp8.net":
                    continue
                params = parse_qs(url.query)
                self.assertEqual(params["li"], ["1881195"])
                self.assertEqual(params["si"], ["20779"])
                self.assertEqual(params["wi"], ["419918"])
                prefix = slug + "__"
                self.assertTrue(params["ws"][0].startswith(prefix))
                placement = params["ws"][0][len(prefix):]
                self.assertIn(placement, expected)
                found.add(placement)
                self.assertEqual(params["dl"], [expected[placement]])
                self.assertTrue(any(p["host"] == url.netloc and p["campaign"] == params["si"][0]
                                    for p in config()), "New creative must still be measured")
            self.assertEqual(found, set(expected))

    def test_daisycon_keeps_media_campaign_destination_and_subid(self):
        for key in ("homewizard", "zendure", "zendure_balkon", "frank_energie"):
            with self.subTest(partner=key):
                partner = affiliates.PARTNERS[key]
                result = urlsplit(affiliates.link(key, "batterij", "keuze"))
                params = parse_qs(result.query, keep_blank_values=True)
                self.assertEqual(result.netloc, urlsplit(partner["base"]).netloc)
                self.assertEqual(params["si"], [partner["si"]])
                self.assertEqual(params["li"], [partner["li"]])
                self.assertEqual(params["wi"], ["419918"])
                self.assertEqual(params["ws"], ["batterij__keuze"])
                self.assertEqual(params["dl"], [urlsplit(partner["url"]).path.lstrip("/")])

    def test_migration_preserves_stream_destination_and_position(self):
        for key in ("ecoflow_stream", "ecoflow_stream_ac"):
            url = affiliates.link(key, "batterij", "vergelijking").replace("&", "&amp;")
            html = f'<a href="{url}">Bekijk</a>'
            rewritten, count = rewrite_links(html, "batterij")
            self.assertEqual(count, 1)
            self.assertEqual(rewritten, html)

    def test_generated_battery_blocks_use_daisycon_without_old_partner(self):
        html = affiliates.block("batterij_kopen", "nieuw-artikel")
        self.assertIn("wi=419918", html)
        self.assertIn("ws=nieuw-artikel__body", html)
        self.assertNotIn("119703", html)
        self.assertIn('rel="sponsored nofollow noopener"', html)

    def test_removed_battery_destination_is_not_promoted_or_generated(self):
        broken = "www.coolblue.nl/thuisbatterijen"
        for partner in affiliates.PARTNERS.values():
            self.assertNotIn(broken, partner["url"])
        root = Path(__file__).resolve().parent.parent
        for path in [*root.glob("*.html"), *root.glob("articles/*.html")]:
            with self.subTest(page=path.name):
                self.assertNotIn(broken, unquote(path.read_text(encoding="utf-8")))

    def test_unknown_coolblue_destination_is_not_changed_to_other_product(self):
        from tools.upgrade_affiliate_links import partner_for_query
        self.assertIsNone(partner_for_query("awinmid=85161&ued=https%3A%2F%2Fwww.coolblue.nl%2Fthuisbatterijen"))
        self.assertEqual(partner_for_query("awinmid=85161&ued=https%3A%2F%2Fwww.coolblue.nl%2Fzonnepanelen"), "coolblue_zonnepanelen")


if __name__ == "__main__":
    unittest.main()
