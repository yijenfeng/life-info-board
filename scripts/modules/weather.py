"""天氣：目前天氣、今天、逐時與 7 天預報（Open-Meteo，免金鑰）。"""
from .common import get_json

WMO_TEXT = {
    0: "晴", 1: "大致晴朗", 2: "局部多雲", 3: "陰",
    45: "霧", 48: "霧淞",
    51: "毛毛雨", 53: "毛毛雨", 55: "較強毛毛雨",
    56: "凍毛毛雨", 57: "凍毛毛雨",
    61: "小雨", 63: "中雨", 65: "大雨",
    66: "凍雨", 67: "凍雨",
    71: "小雪", 73: "中雪", 75: "大雪", 77: "雪粒",
    80: "短暫陣雨", 81: "陣雨", 82: "強陣雨",
    85: "陣雪", 86: "強陣雪",
    95: "雷雨", 96: "雷雨伴冰雹", 99: "強雷雨伴冰雹",
}

WIND_DIRS = ["北", "東北", "東", "東南", "南", "西南", "西", "西北"]


def wind_dir_text(deg):
    if deg is None:
        return None
    return WIND_DIRS[int(((deg % 360) + 22.5) // 45) % 8] + "風"


def fetch(config):
    loc = config["location"]
    cfg = config.get("weather", {})
    hours = int(cfg.get("hourly_hours", 24))
    days = int(cfg.get("forecast_days", 7))
    d = get_json("https://api.open-meteo.com/v1/forecast", {
        "latitude": loc["latitude"],
        "longitude": loc["longitude"],
        "timezone": loc.get("timezone", "Asia/Taipei"),
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,weather_code,wind_speed_10m,wind_direction_10m,is_day",
        "hourly": "temperature_2m,precipitation_probability,weather_code,cloud_cover",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset,uv_index_max",
        "forecast_days": days,
    })

    c = d["current"]
    current = {
        "time": c.get("time"),
        "temp_c": c.get("temperature_2m"),
        "feels_like_c": c.get("apparent_temperature"),
        "humidity_pct": c.get("relative_humidity_2m"),
        "precip_mm": c.get("precipitation"),
        "wind_kmh": c.get("wind_speed_10m"),
        "wind_dir": wind_dir_text(c.get("wind_direction_10m")),
        "is_day": bool(c.get("is_day")),
        "code": c.get("weather_code"),
        "text": WMO_TEXT.get(c.get("weather_code"), "未知"),
    }

    dl = d["daily"]
    daily = []
    for i, date in enumerate(dl["time"]):
        code = dl["weather_code"][i]
        daily.append({
            "date": date,
            "code": code,
            "text": WMO_TEXT.get(code, "未知"),
            "max_c": dl["temperature_2m_max"][i],
            "min_c": dl["temperature_2m_min"][i],
            "rain_chance_pct": dl["precipitation_probability_max"][i],
            "uv_max": dl["uv_index_max"][i],
            "sunrise": dl["sunrise"][i],
            "sunset": dl["sunset"][i],
        })

    hl = d["hourly"]

    # 每日的天氣代碼是「當天最嚴重的一小時」：清晨起霧一小時，整天就變成霧；
    # 某一小時可能飄毛毛雨，整天就變成雨。所以圖示另外用白天 7–17 點來判斷：
    #   1. 當天代碼是雨、而且降雨機率 30% 以上 → 雨
    #   2. 白天一半以上的小時起霧 → 霧
    #   3. 其他看白天平均雲量：25% 以下晴、60% 以下晴時多雲、超過 60% 陰
    day_hours = {}
    for k, t in enumerate(hl["time"]):
        if 7 <= int(t[11:13]) <= 17:
            day_hours.setdefault(t[:10], []).append((hl["weather_code"][k], hl["cloud_cover"][k]))
    for day in daily:
        hrs = day_hours.get(day["date"]) or []
        code = day["code"]
        rainy = code is not None and (51 <= code <= 67 or 80 <= code <= 82 or code >= 95)
        clouds = [cl for _, cl in hrs if cl is not None]
        fog = sum(1 for c_, _ in hrs if c_ in (45, 48))
        if rainy and (day["rain_chance_pct"] or 0) >= 30:
            icon_code = code
        elif hrs and fog * 2 > len(hrs):
            icon_code = 45
        elif clouds:
            avg = sum(clouds) / len(clouds)
            icon_code = 0 if avg <= 25 else (2 if avg <= 60 else 3)
            day["cloud_avg_pct"] = round(avg)
        else:
            icon_code = code
        day["icon_code"] = icon_code
        day["icon_text"] = WMO_TEXT.get(icon_code, "未知")

    now_hour = (c.get("time") or "")[:13]
    start = 0
    for i, t in enumerate(hl["time"]):
        if t[:13] >= now_hour:
            start = i
            break
    hourly = []
    for i in range(start, min(start + hours, len(hl["time"]))):
        code = hl["weather_code"][i]
        hourly.append({
            "time": hl["time"][i],
            "temp_c": hl["temperature_2m"][i],
            "rain_chance_pct": hl["precipitation_probability"][i],
            "code": code,
            "text": WMO_TEXT.get(code, "未知"),
        })

    return {
        "location": loc["name"],
        "source": "Open-Meteo",
        "current": current,
        "today": daily[0] if daily else None,
        "hourly": hourly,
        "daily": daily,
    }
