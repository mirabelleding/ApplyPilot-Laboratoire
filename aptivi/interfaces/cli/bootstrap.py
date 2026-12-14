from __future__ import annotations


def _bootstrap() -> None:
    """Common setup: load env, create dirs, init DB."""
    from aptivi.runtime.config.environment import load_env
    from aptivi.runtime.config.paths import ensure_dirs
    from aptivi.vacancies.storage.schema import init_db

    load_env()
    ensure_dirs()
    init_db()
