"""Kyiv City Express: оголошення з Telegram + (за потреби) розклад з офіційного сайту.

Результат:
  notices.json  - свіжі оголошення каналу @kyiv_city_express (скасування, затримки, зміни маршруту)
  schedule.json - розклад рейсів; лишається таким, як у репозиторії, поки не підключено парсер (див. README)
"""
import json
import os
import random
import re
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

CHANNEL = os.getenv("KCE_CHANNEL", "kyiv_city_express")
SITE = "https://kyivcityexpress.uz.gov.ua"
ROUTES_URL = SITE + "/train-routes"
TG_PAGES = 3
KEEP = 20
SNIPPET = 360
KYIV = ZoneInfo("Europe/Kyiv")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "uk-UA,uk;q=0.9,en;q=0.8",
}
PROXY = os.getenv("PROXY_URL")
PROXY_KEY = os.getenv("PROXY_KEY")

KINDS = (
    ("cancel", re.compile(r"скасов|не курсуват|не курсує|не буде курсув")),
    ("delay", re.compile(r"затрим|запізн|із запізненням")),
    ("change", re.compile(r"змін|півкільц|обмежен|оминаюч|не працю|призупин|відновил|відновлен")),
    ("extra", re.compile(r"додатков")),
)


def clean(t):
    return re.sub(r"\s+", " ", t or "").strip()


def kind_of(text):
    low = (text or "").lower()
    for kind, rx in KINDS:
        if rx.search(low):
            return kind
    return "info"


def http_get(url):
    for attempt in range(2):
        if PROXY:
            r = requests.get(PROXY, params={"key": PROXY_KEY, "url": url}, headers=HEADERS, timeout=20)
        else:
            r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code not in (408, 429, 500, 502, 503, 504):
            return r
        time.sleep(1.0 * (attempt + 1) + random.uniform(0.1, 0.4))
    return r


def parse_channel_html(html, name=CHANNEL):
    """Повертає (пости, мінімальний id). Окремо від мережі, щоб це можна було тестувати."""
    soup = BeautifulSoup(html, "html.parser")
    posts, ids = [], []
    for wrap in soup.find_all("div", class_="tgme_widget_message_wrap"):
        owner = wrap.find("div", class_="tgme_widget_message")
        post_id = owner.get("data-post") if owner else None
        if post_id and post_id.split("/")[-1].isdigit():
            ids.append(int(post_id.split("/")[-1]))
        text_div = wrap.select_one("div.tgme_widget_message_text.js-message_text")
        time_tag = wrap.find("time", class_="time")
        if not text_div or not time_tag or not time_tag.get("datetime"):
            continue
        dt = datetime.fromisoformat(time_tag["datetime"])
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        text = clean(text_div.get_text(separator=" "))
        posts.append({
            "text": text,
            "time": dt,
            "url": f"https://t.me/{post_id}" if post_id else f"https://t.me/{name}",
        })
    return posts, (min(ids) if ids else None)


def fetch_notices():
    posts, before, error = [], None, None
    for page in range(TG_PAGES):
        url = f"https://t.me/s/{CHANNEL}" + (f"?before={before}" if before else "")
        try:
            r = http_get(url)
        except Exception as e:
            error = str(e)[:120]
            break
        if r.status_code != 200:
            error = f"HTTP {r.status_code}"
            break
        page_posts, new_before = parse_channel_html(r.text)
        posts.extend(page_posts)
        if not new_before or new_before == before:
            break
        before = new_before
        time.sleep(random.uniform(0.15, 0.35))
    posts.sort(key=lambda p: p["time"], reverse=True)
    out = []
    for p in posts[:KEEP]:
        out.append({
            "kind": kind_of(p["text"]),
            "text": p["text"][:SNIPPET] + ("…" if len(p["text"]) > SNIPPET else ""),
            "time": p["time"].astimezone(KYIV).strftime("%d.%m.%Y %H:%M"),
            "ts": p["time"].astimezone(timezone.utc).isoformat(),
            "url": p["url"],
        })
    return out, error


def save_debug_routes_page():
    """Зберігає сторінку рейсів, щоб підключити парсер розкладу (див. README)."""
    try:
        r = http_get(ROUTES_URL)
        with open("debug_train_routes.html", "w", encoding="utf-8") as f:
            f.write(f"<!-- HTTP {r.status_code} {ROUTES_URL} -->\n{r.text}")
        print(f"[ROUTES] HTTP {r.status_code}, {len(r.text)} байт збережено")
    except Exception as e:
        print(f"[ROUTES ERR] {e}")


def main():
    now = datetime.now(KYIV)
    notices, error = fetch_notices()
    prev = []
    try:
        with open("notices.json", encoding="utf-8") as f:
            prev = json.load(f).get("notices", [])
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    if not notices and prev:  # канал не відповів — лишаємо попереднє, але позначаємо помилку
        notices = prev
    result = {
        "checked_at": now.strftime("%d.%m.%Y %H:%M"),
        "checked_ts": now.astimezone(timezone.utc).isoformat(),
        "channel": "@" + CHANNEL,
        "error": error,
        "notices": notices,
    }
    with open("notices.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"notices: {len(notices)}, error: {error}")
    if os.getenv("SAVE_DEBUG"):
        save_debug_routes_page()


if __name__ == "__main__":
    main()
