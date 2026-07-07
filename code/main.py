#!/usr/bin/env python3
"""R-AI-OS Weather extension."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

CACHE_PATH = Path(".raios-weather-cache.json")
ENV_PATH = Path(".env")
CACHE_TTL_SECONDS = 600
USER_AGENT = "raios-weather/1.0"


@dataclass(frozen=True)
class WeatherSettings:
    location: str
    units: str
    language: str


def read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    try:
        content = path.read_text(encoding="utf-8")
    except OSError:
        return values

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def settings() -> WeatherSettings:
    env = read_env_file(ENV_PATH)
    location = env.get("weather_location") or os.environ.get("WEATHER_LOCATION") or ""
    units = env.get("weather_units") or os.environ.get("WEATHER_UNITS") or "metric"
    language = env.get("weather_lang") or os.environ.get("WEATHER_LANG") or "en"
    return WeatherSettings(
        location=location.strip(),
        units=units.strip().lower() or "metric",
        language=language.strip() or "en",
    )


def icon_for(description: str) -> str:
    text = description.lower()
    if any(word in text for word in ("thunder", "storm")):
        return "⛈"
    if any(word in text for word in ("snow", "sleet", "blizzard")):
        return "❄"
    if any(word in text for word in ("rain", "shower", "drizzle")):
        return "🌧"
    if any(word in text for word in ("fog", "mist", "haze")):
        return "🌫"
    if any(word in text for word in ("cloud", "overcast")):
        return "☁"
    if any(word in text for word in ("clear", "sun")):
        return "☀"
    return "🌤"


def cache_valid(cache: dict[str, Any]) -> bool:
    fetched_at = float(cache.get("fetched_at") or 0.0)
    return (time.time() - fetched_at) < CACHE_TTL_SECONDS


def load_cache() -> dict[str, Any] | None:
    try:
        payload = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if isinstance(payload, dict):
        return payload
    return None


def save_cache(payload: dict[str, Any]) -> None:
    CACHE_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def fetch_weather(settings: WeatherSettings) -> dict[str, Any]:
    location = settings.location
    path = quote(location, safe="") if location else ""
    params = urlencode({"format": "j1", "lang": settings.language})
    url = f"https://wttr.in/{path}?{params}"
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=8) as response:
        payload = json.loads(response.read())
    if not isinstance(payload, dict):
        raise ValueError("Weather provider returned an invalid payload")

    current = (payload.get("current_condition") or [{}])[0]
    nearest_area = (payload.get("nearest_area") or [{}])[0]
    weather_desc = ""
    desc_list = current.get("weatherDesc") or []
    if isinstance(desc_list, list) and desc_list:
        weather_desc = str((desc_list[0] or {}).get("value") or "").strip()

    area_name = ""
    area_list = nearest_area.get("areaName") or []
    if isinstance(area_list, list) and area_list:
        area_name = str((area_list[0] or {}).get("value") or "").strip()
    if not area_name:
        country_list = nearest_area.get("country") or []
        if isinstance(country_list, list) and country_list:
            area_name = str((country_list[0] or {}).get("value") or "").strip()

    data = {
        "fetched_at": time.time(),
        "units": settings.units,
        "location": area_name or location or "Unknown",
        "temperature_c": str(current.get("temp_C") or "").strip(),
        "temperature_f": str(current.get("temp_F") or "").strip(),
        "feels_like_c": str(current.get("FeelsLikeC") or "").strip(),
        "feels_like_f": str(current.get("FeelsLikeF") or "").strip(),
        "humidity": str(current.get("humidity") or "").strip(),
        "wind_kph": str(current.get("windspeedKmph") or "").strip(),
        "wind_mph": str(current.get("windspeedMiles") or "").strip(),
        "description": weather_desc,
        "icon": icon_for(weather_desc),
        "raw": payload,
    }
    return data


def get_snapshot(force_refresh: bool = False) -> dict[str, Any]:
    cached = load_cache()
    if not force_refresh and cached and cache_valid(cached):
        return cached

    weather = fetch_weather(settings())
    save_cache(weather)
    return weather


def unit_suffix(units: str) -> str:
    return "°F" if units == "imperial" else "°C"


def render_summary(snapshot: dict[str, Any]) -> str:
    cfg = settings()
    temp_key = "temperature_f" if cfg.units == "imperial" else "temperature_c"
    feels_key = "feels_like_f" if cfg.units == "imperial" else "feels_like_c"
    wind_key = "wind_mph" if cfg.units == "imperial" else "wind_kph"
    temp = snapshot.get(temp_key, "")
    feels = snapshot.get(feels_key, "")
    wind = snapshot.get(wind_key, "")
    location = snapshot.get("location", "Unknown")
    desc = snapshot.get("description", "")
    icon = snapshot.get("icon", "🌤")
    parts = [
        f"{icon} {location}",
        f"{temp}{unit_suffix(cfg.units)}" if temp else "",
        desc,
        f"feels {feels}{unit_suffix(cfg.units)}" if feels else "",
        f"wind {wind}{'mph' if cfg.units == 'imperial' else 'km/h'}" if wind else "",
    ]
    return "  ".join(part for part in parts if part)


def render_offline_summary() -> str:
    cfg = settings()
    location = cfg.location or "unknown location"
    return f"🌤 {location}  Weather unavailable (offline)"


def cmd_status(force_refresh: bool = False) -> int:
    try:
        snapshot = get_snapshot(force_refresh=force_refresh)
    except Exception as exc:
        cached = load_cache()
        if cached:
            print(render_summary(cached))
            print(f"(stale cache) {exc}", file=sys.stderr)
            return 0
        print(render_offline_summary())
        print(f"(offline) {exc}", file=sys.stderr)
        return 0
    print(render_summary(snapshot))
    return 0


def cmd_refresh() -> int:
    try:
        snapshot = get_snapshot(force_refresh=True)
    except Exception as exc:
        print(f"refresh failed: {exc}", file=sys.stderr)
        return 1
    print(render_summary(snapshot))
    return 0


def cmd_details() -> int:
    try:
        snapshot = get_snapshot(force_refresh=False)
    except Exception as exc:
        cached = load_cache()
        if cached:
            print(json.dumps(cached, ensure_ascii=False, indent=2))
            print(f"(stale cache) {exc}", file=sys.stderr)
            return 0
        print(f"weather fetch failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(snapshot, ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="raios-weather")
    parser.add_argument("command", nargs="?", default="status", choices=("status", "refresh", "details"))
    args = parser.parse_args(argv)

    if args.command == "status":
        return cmd_status()
    if args.command == "refresh":
        return cmd_refresh()
    if args.command == "details":
        return cmd_details()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
