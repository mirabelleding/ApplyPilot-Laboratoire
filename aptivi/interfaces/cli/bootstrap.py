from __future__ import annotations


def _bootstrap() -> None:
    """Common setup: load env, create dirs, init DB."""
    from aptivi.runtime.config import ensure_dirs, load_env
    from aptivi.vacancies.storage.schema import init_db

    load_env()
    ensure_dirs()
    init_db()
