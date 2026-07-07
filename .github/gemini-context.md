

## Auto-generated signatures
<!-- Updated by gen-context.js -->
You are a coding assistant with complete knowledge of this codebase.
The following code signatures were extracted by SigMap v6.15.0 on 2026-07-07T22:17:59.741Z.

These signatures represent every public function, class, and type in the project.
Refer to them when answering questions about code structure, APIs, and implementation.
Before answering questions about specific code areas, suggest running `sigmap ask "<query>"` to get the most relevant files. After config changes, `sigmap validate` confirms coverage.

## Code Signatures

## deps
```
code/main.py ← __future__
```

## code

### code/main.py
```
@dataclass WeatherSettings(location, units, language)  :24-27
def read_env_file(path: Path) → dict[str, str]  :30-43
def settings() → WeatherSettings  :46-55
def icon_for(description: str) → str  :58-72
def cache_valid(cache: dict[str, Any]) → bool  :75-77
def load_cache() → dict[str, Any] | None  :80-87
def save_cache(payload: dict[str, Any]) → None  :90-91
def fetch_weather(settings: WeatherSettings) → dict[str, Any]  :94-136
def get_snapshot(force_refresh: bool) → dict[str, Any]  :139-146
def unit_suffix(units: str) → str  :149-150
def render_summary(snapshot: dict[str, Any]) → str  :153-171
def render_offline_summary() → str  :174-177
def cmd_status(force_refresh: bool) → int  :180-193
def cmd_refresh() → int  :196-203
def cmd_details() → int  :206-218
def main(argv: list[str] | None) → int  :221-232
```
