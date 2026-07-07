# kaira-weather

R-AI-OS weather extension.

## Repository

- **GitHub:** https://github.com/alazndy/raios-weather
- **Description:** Standard-library Python weather extension for R-AI-OS, with live `wttr.in` fetches, offline cache fallback, and forecast details for GNOME top-bar integration.

This extension fetches current weather from `wttr.in`, caches the last snapshot locally, and exposes it through the standard `raios ext` extension flow.

## What It Does

- `status`: prints a compact weather summary
- `refresh`: forces a fresh fetch and updates the cache
- `details`: prints the cached or live payload as JSON

## Structure

```
raios-weather/
├── code/
│   └── main.py
├── raios-extension.toml
├── memory.md
└── gitrepo.md
```

## Usage

```bash
cd /home/alaz/dev/tools/raios-weather
raios ext kaira-weather status
raios ext kaira-weather refresh
raios ext kaira-weather details
```

Set optional config values from the extension UI or by editing `.env`:

- `weather_location`: city or query accepted by `wttr.in`
- `weather_units`: `metric` or `imperial`
- `weather_lang`: response language, e.g. `en` or `tr`

## Stack

- Python 3.10+
- Standard library only
- R-AI-OS extension manifest format
