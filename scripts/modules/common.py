import json
import math
import urllib.request
import urllib.parse

UA = "life-info-board/1.0 (+https://github.com)"


def get(url, params=None, timeout=30):
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def get_json(url, params=None, timeout=30):
    return json.loads(get(url, params, timeout).decode("utf-8"))


def distance_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


# Taiwan AQI categories (環境部標準)
AQI_LEVELS = [
    (50, "良好", "green"),
    (100, "普通", "yellow"),
    (150, "對敏感族群不健康", "orange"),
    (200, "對所有族群不健康", "red"),
    (300, "非常不健康", "purple"),
    (10**9, "危害", "maroon"),
]


def aqi_level(aqi):
    if aqi is None:
        return None, None
    for limit, text, color in AQI_LEVELS:
        if aqi <= limit:
            return text, color
    return None, None


def to_num(v):
    try:
        if v is None or v == "" or v == "-":
            return None
        f = float(v)
        return int(f) if f.is_integer() else f
    except (TypeError, ValueError):
        return None
