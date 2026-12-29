"""每日一句：從 phrases/en.json、phrases/ja.json 依日期輪流挑句子（台灣時間換日）。
兩個檔案各 2,190 句，每天各 2 句，1,095 天（3 年）內不會重複，之後再從頭輪。
看板本身也會讀這兩個檔案自己算（按 Next 會往後跳一天），這裡算的是後備用的。
想加句子，直接在檔案後面加就好（加了之後輪的順序會跟著改）。"""
import json
import os
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TW = timezone(timedelta(hours=8))


PER_DAY = 2  # 每種語言每天幾句


def _pick(name, day):
    with open(os.path.join(ROOT, "phrases", f"{name}.json"), encoding="utf-8") as f:
        items = json.load(f)
    start = day * PER_DAY
    return [items[(start + i) % len(items)] for i in range(PER_DAY)]


def fetch(config):
    today = datetime.now(TW).date()
    day = today.toordinal()
    return {
        "date": today.isoformat(),
        "en": _pick("en", day),
        "ja": _pick("ja", day),
    }
