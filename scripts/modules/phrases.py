"""每日一句：從 phrases/en.json、phrases/ja.json 依日期輪流挑一句（台灣時間換日）。
想加句子，直接在這兩個檔案後面加就好。"""
import json
import os
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TW = timezone(timedelta(hours=8))


def _pick(name, day):
    with open(os.path.join(ROOT, "phrases", f"{name}.json"), encoding="utf-8") as f:
        items = json.load(f)
    return items[day % len(items)]


def fetch(config):
    today = datetime.now(TW).date()
    day = today.toordinal()
    return {
        "date": today.isoformat(),
        "en": _pick("en", day),
        "ja": _pick("ja", day),
    }
