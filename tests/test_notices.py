import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scraper as S  # noqa: E402

HTML = """
<div class="tgme_widget_message_wrap"><div class="tgme_widget_message" data-post="kyiv_city_express/101">
<div class="tgme_widget_message_text js-message_text">Рейси А18 та А20 <b>скасовано</b> 29 листопада.</div>
<a class="tgme_widget_message_date"><time datetime="2026-11-28T18:30:00+00:00" class="time">20:30</time></a></div></div>
<div class="tgme_widget_message_wrap"><div class="tgme_widget_message" data-post="kyiv_city_express/102">
<div class="tgme_widget_message_text js-message_text">Затримуються рейси А01 та А03.</div>
<a class="tgme_widget_message_date"><time datetime="2026-11-28T19:00:00+00:00" class="time">21:00</time></a></div></div>
<div class="tgme_widget_message_wrap"><div class="tgme_widget_message" data-post="kyiv_city_express/103">
<div class="tgme_widget_message_text js-message_text">Фото без дати не має time-тегу</div></div></div>
"""


class Kinds(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual(S.kind_of("Рейси скасовано"), "cancel")
        self.assertEqual(S.kind_of("Затримуються рейси"), "delay")
        self.assertEqual(S.kind_of("Електричка курсує півкільцем"), "change")
        self.assertEqual(S.kind_of("Додаткові рейси на вечір"), "extra")
        self.assertEqual(S.kind_of("Гарного дня!"), "info")


class Parse(unittest.TestCase):
    def test_parse_channel_html(self):
        posts, min_id = S.parse_channel_html(HTML)
        self.assertEqual(len(posts), 2)  # пост без time пропущено
        self.assertEqual(min_id, 101)
        self.assertEqual(posts[0]["url"], "https://t.me/kyiv_city_express/101")
        self.assertIn("скасовано", posts[0]["text"])
        self.assertEqual(posts[1]["time"].hour, 19)


if __name__ == "__main__":
    unittest.main()
