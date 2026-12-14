"""Compatibility entry point for the supervised Gmail correspondence client."""

from aptivi.automation.integrations.gmail_mcp import main

if __name__ == "__main__":
    main(["--correspondence"])
