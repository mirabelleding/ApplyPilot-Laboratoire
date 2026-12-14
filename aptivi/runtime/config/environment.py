from aptivi.runtime.config import paths as config_paths


def load_env():
    """Load environment variables from ~/.aptivi/settings/.env if it exists."""
    from dotenv import load_dotenv

    if config_paths.ENV_PATH.exists():
        load_dotenv(config_paths.ENV_PATH)
    # Also try CWD .env as fallback
    load_dotenv()
