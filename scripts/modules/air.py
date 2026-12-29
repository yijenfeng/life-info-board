"""空氣品質：有 MOENV_API_KEY 時用環境部測站即時 AQI，否則用 Open-Meteo 模型估算。"""
import os
from .common import get_json, distance_km, aqi_level, to_num


def _moenv(config, key):
    loc = config["location"]
    want = (config.get("air", {}).get("moenv_station") or "").strip()
    d = get_json("https://data.moenv.gov.tw/api/v2/aqx_p_432",
                 {"api_key": key, "format": "json", "limit": 1000})
    records = d.get("records", d) if isinstance(d, dict) else d
    if not records:
        raise RuntimeError("環境部沒有回傳測站資料")

    pick = None
    if want:
        pick = next((r for r in records if r.get("sitename") == want), None)
    if pick is None:
        best = None
        for r in records:
            lat, lon = to_num(r.get("latitude")), to_num(r.get("longitude"))
            if lat is None or lon is None or to_num(r.get("aqi")) is None:
                continue
            dist = distance_km(loc["latitude"], loc["longitude"], lat, lon)
            if best is None or dist < best[0]:
                best = (dist, r)
        if best is None:
            raise RuntimeError("找不到有 AQI 的測站")
        pick = best[1]

    lat, lon = to_num(pick.get("latitude")), to_num(pick.get("longitude"))
    aqi = to_num(pick.get("aqi"))
    level, color = aqi_level(aqi)
    return {
        "source": "環境部空氣品質監測網",
        "station": pick.get("sitename"),
        "county": pick.get("county"),
        "distance_km": round(distance_km(loc["latitude"], loc["longitude"], lat, lon), 1) if lat and lon else None,
        "time": pick.get("publishtime"),
        "aqi": aqi,
        "level": pick.get("status") or level,
        "color": color,
        "main_pollutant": pick.get("pollutant") or None,
        "pm25": to_num(pick.get("pm2.5")),
        "pm25_avg": to_num(pick.get("pm2.5_avg")),
        "pm10": to_num(pick.get("pm10")),
        "o3": to_num(pick.get("o3")),
        "estimated": False,
    }


def _open_meteo(config):
    loc = config["location"]
    d = get_json("https://air-quality-api.open-meteo.com/v1/air-quality", {
        "latitude": loc["latitude"],
        "longitude": loc["longitude"],
        "timezone": loc.get("timezone", "Asia/Taipei"),
        "current": "us_aqi,pm2_5,pm10,ozone,nitrogen_dioxide",
    })
    c = d["current"]
    aqi = to_num(c.get("us_aqi"))
    level, color = aqi_level(aqi)
    return {
        "source": "Open-Meteo（模型估算）",
        "station": None,
        "county": None,
        "distance_km": None,
        "time": c.get("time"),
        "aqi": aqi,
        "level": level,
        "color": color,
        "main_pollutant": None,
        "pm25": to_num(c.get("pm2_5")),
        "pm25_avg": None,
        "pm10": to_num(c.get("pm10")),
        "o3": to_num(c.get("ozone")),
        "estimated": True,
    }


def fetch(config):
    key = os.environ.get("MOENV_API_KEY", "").strip()
    out = None
    fallback_reason = None
    if key:
        try:
            out = _moenv(config, key)
        except Exception as e:  # fall back to model data
            fallback_reason = f"環境部資料讀取失敗：{type(e).__name__}"
    if out is None:
        out = _open_meteo(config)
        if fallback_reason:
            out["fallback_reason"] = fallback_reason
    out["location"] = config["location"]["name"]
    return out
