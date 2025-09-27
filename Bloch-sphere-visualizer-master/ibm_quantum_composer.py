"""Compatibility shim for the relocated IBM Quantum Composer Streamlit page."""

from __future__ import annotations

import runpy
from pathlib import Path


def main() -> None:
    """Delegate execution to the Streamlit module under streamlit-app."""
    project_root = Path(__file__).resolve().parent
    streamlit_page = project_root / "streamlit-app" / "ibm_quantum_composer.py"

    if not streamlit_page.exists():
        raise FileNotFoundError(
            "Expected Streamlit composer module at 'streamlit-app/ibm_quantum_composer.py' but it was not found."
        )

    runpy.run_path(streamlit_page, run_name="__main__")


if __name__ == "__main__":
    main()
