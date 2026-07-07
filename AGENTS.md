

## Tools

<!-- sigmap-tools -->

```json
[
  {
    "name": "sigmap_ask",
    "description": "Rank source files by relevance to a natural-language query. Run before exploring the codebase.",
    "command": "sigmap ask \"$QUERY\""
  },
  {
    "name": "sigmap_validate",
    "description": "Validate SigMap config and measure context coverage. Run after changing config or source dirs.",
    "command": "sigmap validate"
  },
  {
    "name": "sigmap_judge",
    "description": "Score an LLM response for groundedness against source context. Use to verify answer quality.",
    "command": "sigmap judge --response \"$RESPONSE\" --context \"$CONTEXT\""
  },
  {
    "name": "sigmap_query",
    "description": "Rank all files by relevance using TF-IDF and write a focused mini-context.",
    "command": "sigmap --query \"$QUERY\" --context"
  },
  {
    "name": "sigmap_weights",
    "description": "Show learned file-ranking multipliers accumulated from past sessions.",
    "command": "sigmap weights"
  }
]
```

## Auto-generated signatures
<!-- Updated by gen-context.js -->
# Code signatures

## SigMap commands

| When | Command |
|------|---------|
| Before answering a question | `sigmap ask "<your question>"` |
| After code changes | `sigmap validate` |
| To query by topic | `sigmap --query "<topic>"` |

Always run `sigmap ask` or `sigmap --query` before searching for files relevant to a task.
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
