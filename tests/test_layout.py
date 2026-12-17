from html import unescape
import re
import unittest
from urllib.parse import parse_qs, urlsplit

from tools import pagegen, sync_layout
from tools.sync_affiliate_tracking import config
import affiliates


class LayoutTest(unittest.TestCase):
    def test_static_pages_and_template_use_the_same_layout(self):
        for path in sync_layout.pages():
            with self.subTest(page=path.name):
                html = path.read_text(encoding="utf-8")
                self.assertEqual(html.count(sync_layout.CSS), 1)
                self.assertEqual(html.count(sync_layout.FOOTER), 1)
                self.assertEqual(html.count('id="hoofdinhoud"'), 1)
                self.assertEqual(html.count('<main'), 1)
                self.assertEqual(html.count('</main>'), 1)
                self.assertNotIn('class="breaking"', html)
                self.assertIn("includes(window.location.hostname)", html)
                self.assertIn(sync_layout.header(sync_layout.section(path, html)), html)
                self.assertEqual(sync_layout.render(path, html), html)
                if path.parent.name == "articles":
                    self.assertEqual(html.count('class="active" aria-current="true"'), 1)

    def test_new_guide_inherits_header_footer_and_current_section(self):
        html = pagegen.page(path="/test", title="Gids", description="Test",
                            body='<main class="page-wrap">Inhoud</main>',
                            schema=[], active="/contracten")
        self.assertIn(sync_layout.header("/contracten"), html)
        self.assertIn(sync_layout.FOOTER, html)
        self.assertIn(sync_layout.CSS, html)
        self.assertIn('<main id="hoofdinhoud"', html)
        self.assertNotIn('class="breaking"', html)

    def test_new_campaigns_keep_medium_subid_and_information_page(self):
        expected = {
            "essent_vast": ("9787", "1437653", "energie/energiecontract/vast"),
            "vattenfall_zon": ("2036", "119986", "zonnepanelen/energiecontract-met-zonnepanelen/"),
            "homewizard_p1": ("18407", "1795784", "nl/shop/wi-fi-p1-meter/"),
            "homewizard": ("18407", "1795784", "nl/plug-in-battery/"),
        }
        seen = set()
        refs = set()
        for path in sync_layout.pages():
            html = path.read_text(encoding="utf-8")
            for box in re.findall(r'<aside class="choice".*?</aside>', html, re.S):
                if 'sponsored' in box:
                    self.assertLess(box.index("Advertentie"), box.index('class="choice-link"'))
                for tag in re.findall(r'<a class="choice-link"[^>]+>', box):
                    self.assertIn('rel="sponsored nofollow noopener"', tag)
                    url = urlsplit(unescape(re.search(r'href="([^"]+)"', tag)[1]))
                    params = parse_qs(url.query)
                    if "si" not in params:
                        continue
                    self.assertEqual(params["wi"], [affiliates.DAISYCON_MEDIA])
                    ref = params["ws"][0]
                    self.assertTrue(ref.startswith(re.sub(r"^\d{4}-\d\d-\d\d-", "", path.stem) + "__"))
                    self.assertNotIn(ref, refs)
                    refs.add(ref)
                    for key, (campaign, creative, destination) in expected.items():
                        if params["si"] != [campaign]:
                            continue
                        # HomeWizard heeft twee producten binnen dezelfde campagne.
                        if campaign == "18407" and (key == "homewizard_p1") != ref.endswith("__p1-meter"):
                            continue
                        self.assertEqual(params["li"], [creative])
                        self.assertEqual(params["dl"], [destination])
                        self.assertTrue(any(item["host"] == url.hostname and
                                            item["campaign"] == campaign for item in config()))
                        self.assertEqual(url.geturl(), affiliates.link(key, *ref.split("__", 1)))
                        seen.add(key)
        self.assertEqual(seen, set(expected))


if __name__ == "__main__":
    unittest.main()
