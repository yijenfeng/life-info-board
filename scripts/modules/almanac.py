"""農曆與節氣：用 lunar_python 計算（台灣時間，和北京時間同為 UTC+8）。"""
from datetime import datetime, timezone, timedelta

from lunar_python import Solar

TW = timezone(timedelta(hours=8))

# lunar_python 的節氣名稱是簡體，轉成繁體
TRAD = {"惊蛰": "驚蟄", "谷雨": "穀雨", "小满": "小滿", "芒种": "芒種", "处暑": "處暑"}
MONTHS = ["", "正月", "二月", "三月", "四月", "五月", "六月", "七月", "八月", "九月", "十月", "十一月", "十二月"]
ZODIAC_TRAD = {"鼠": "鼠", "牛": "牛", "虎": "虎", "兔": "兔", "龙": "龍", "蛇": "蛇", "马": "馬", "羊": "羊", "猴": "猴", "鸡": "雞", "狗": "狗", "猪": "豬"}


def _t(name):
    return TRAD.get(name, name)


def _term(jq):
    d = jq.getSolar()
    return {"name": _t(jq.getName()), "date": d.toYmd(), "time": d.toYmdHms()[11:16]}


def fetch(config):
    now = datetime.now(TW)
    lunar = Solar.fromYmd(now.year, now.month, now.day).getLunar()
    m = lunar.getMonth()
    month = ("閏" if m < 0 else "") + MONTHS[abs(m)]
    today_term = lunar.getJieQi()
    return {
        "date": now.date().isoformat(),
        "lunar": {
            "year": lunar.getYearInGanZhi() + "年",
            "zodiac": ZODIAC_TRAD.get(lunar.getYearShengXiao(), lunar.getYearShengXiao()),
            "month": month,
            "day": lunar.getDayInChinese(),
            "text": month + lunar.getDayInChinese(),
        },
        "term_today": _t(today_term) if today_term else None,
        "term_prev": _term(lunar.getPrevJieQi()),
        "term_next": _term(lunar.getNextJieQi()),
    }
