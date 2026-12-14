import os
import re

from aptivi.runtime.config.environment import load_env


def _size_setting(name: str, default: str, separator: str) -> str:
    value = os.getenv(name, default).strip()

    if not re.fullmatch(
        rf"[1-9][0-9]*{re.escape(separator)}[1-9][0-9]*",
        value,
    ):
        raise ValueError(
            f"{name} must be specified as width{separator}height "
            "using positive integers"
        )

    return value


load_env()

_tailor_resume = (
    os
    .getenv("APTIVI_TAILOR_RESUME", "true")
    .strip()
    .lower()
)

if _tailor_resume not in {"true", "false"}:
    raise ValueError("APTIVI_TAILOR_RESUME must be true or false")

TAILOR_RESUME = _tailor_resume == "true"

_simplify_enabled = (
    os
    .getenv("APTIVI_SIMPLIFY_ENABLED", "false")
    .strip()
    .lower()
)

if _simplify_enabled not in {"true", "false"}:
    raise ValueError(
        "APTIVI_SIMPLIFY_ENABLED must be true or false",
    )

SIMPLIFY_ENABLED = _simplify_enabled == "true"

DEFAULTS = {
    "min_score": 7,
    "max_apply_attempts": 3,
    "max_tailor_attempts": 5,
    "poll_interval": 60,
    "window_size": _size_setting(
        "APTIVI_WINDOW_SIZE", "1024,768", ",",
    ),
    "viewport": _size_setting(
        "APTIVI_VIEWPORT_SIZE", "1280x900", "x",
    ),
    "apply_timeout": 600,
    "inactivity_timeout": 120,
    "tool_timeout": 90,
    "max_tool_calls": 120,
}
