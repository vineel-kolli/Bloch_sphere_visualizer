"""Entry stub to preserve compatibility after migration to streamlit-app/app.py."""

from __future__ import annotations

import runpy
from pathlib import Path


def main() -> None:
    """Run the relocated Streamlit application."""
    project_root = Path(__file__).resolve().parent
    streamlit_entry = project_root / "streamlit-app" / "app.py"

    if not streamlit_entry.exists():
        raise FileNotFoundError(
            "Expected Streamlit entry point at 'streamlit-app/app.py' but it was not found."
        )

    runpy.run_path(streamlit_entry, run_name="__main__")


if __name__ == "__main__":
    main()
