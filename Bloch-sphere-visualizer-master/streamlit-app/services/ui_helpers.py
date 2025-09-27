"""UI utilities: theming, navigation, and delightful touches."""
from __future__ import annotations

from datetime import datetime
from functools import lru_cache
from typing import Dict, Iterable, Optional

import requests
import streamlit as st
from streamlit_lottie import st_lottie
from streamlit_option_menu import option_menu


START_TIME = datetime.utcnow()


@lru_cache(maxsize=4)
def fetch_lottie(url: str) -> Optional[Dict]:
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
    except requests.RequestException:
        return None
    return None


def render_lottie(url: str, height: int = 220) -> None:
    animation = fetch_lottie(url)
    if animation:
        st_lottie(animation, height=height, key=f"lottie-{url}")


def inject_global_styles() -> None:
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;600;700&family=Space+Grotesk:wght@300;400;500;600&display=swap');

            html, body, [class*="css"]  {
                font-family: 'Space Grotesk', sans-serif !important;
                background: radial-gradient(circle at top, rgba(10, 18, 32, 0.95), #04070F 80%);
            }

            .stApp {
                background: linear-gradient(135deg, rgba(7, 10, 25, 0.98), rgba(11, 23, 45, 0.92));
                color: #E0F7FA;
            }

            .glass-card {
                background: linear-gradient(135deg, rgba(12, 24, 46, 0.85), rgba(3, 12, 32, 0.65));
                border: 1px solid rgba(0, 213, 255, 0.18);
                box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
                border-radius: 18px;
                padding: 24px;
                backdrop-filter: blur(18px);
            }

            .glow-button button {
                font-family: 'Orbitron', sans-serif !important;
                letter-spacing: 0.05em;
                background: radial-gradient(circle, rgba(0, 212, 255, 0.9), rgba(0, 118, 255, 0.6));
                color: #0B1022 !important;
                border-radius: 999px !important;
                border: none !important;
                box-shadow: 0 12px 30px rgba(0, 204, 255, 0.3);
                transition: transform 0.25s ease, box-shadow 0.25s ease;
            }

            .glow-button button:hover {
                transform: translateY(-2px) scale(1.01);
                box-shadow: 0 16px 36px rgba(0, 204, 255, 0.45);
            }

            .sidebar .sidebar-content {
                background: rgba(5, 10, 25, 0.85);
            }

            .stTextInput > div > div > input, .stNumberInput input, .stSelectbox > div > div, .stTextArea textarea {
                background: rgba(11, 20, 35, 0.85) !important;
                color: #E4F9FF !important;
                border-radius: 12px !important;
                border: 1px solid rgba(0, 212, 255, 0.25) !important;
            }

            .stTabs [data-baseweb="tab-list"] {
                gap: 12px;
            }

            .stTabs [data-baseweb="tab"] {
                background: rgba(8, 15, 32, 0.75);
                border-radius: 14px 14px 0 0;
                padding: 12px 20px;
                color: #8BD8FF;
                font-weight: 500;
            }

            .stTabs [aria-selected="true"] {
                box-shadow: inset 0 -4px 0 0 #00D4FF;
                color: #FFFFFF !important;
                background: rgba(0, 212, 255, 0.15) !important;
            }

            .stProgress > div > div > div > div {
                background-color: #00F5FF;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def sidebar_navigation() -> str:
    with st.sidebar:
        st.markdown("## 🚀 Quantum Command Console")
        options = ["Welcome", "Circuit Builder", "Analytics", "Health"]
        default = st.session_state.get("sidebar_navigation", "Welcome")
        choice = option_menu(
            menu_title="Navigate",
            options=options,
            icons=["house", "cpu", "graph-up", "activity"],
            menu_icon="moon-stars",
            default_index=options.index(default) if default in options else 0,
            styles={
                "container": {
                    "background-color": "rgba(6, 12, 28, 0.6)",
                    "padding": "1rem",
                    "border-radius": "18px",
                    "box-shadow": "0 14px 28px rgba(0,0,0,0.35)",
                },
                "icon": {"color": "#00D4FF", "font-size": "18px"},
                "nav-link": {
                    "font-size": "15px",
                    "margin": "6px 0",
                    "border-radius": "12px",
                    "text-transform": "uppercase",
                    "letter-spacing": "0.08em",
                    "color": "#b9d6ff",
                },
                "nav-link-selected": {
                    "background": "linear-gradient(90deg, rgba(0, 212, 255, 0.3), rgba(0, 118, 255, 0.4))",
                    "color": "#FFFFFF",
                },
            },
        )
        st.session_state.sidebar_navigation = choice
        st.markdown("---")
        st.caption("Quantum Bloch Sphere • Crafted for the next wave of explorers.")
    return choice


def uptime_seconds() -> int:
    return int((datetime.utcnow() - START_TIME).total_seconds())


def render_system_health() -> Dict[str, str]:
    import platform

    try:
        import psutil
    except ImportError:  # pragma: no cover - guard for missing optional dependency
        return {
            "platform": platform.platform(),
            "python": platform.python_version(),
            "memory": "psutil missing",
            "cpu": "psutil missing",
            "uptime": "--",
            "boot": "--",
        }

    uptime = uptime_seconds()
    return {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "memory": f"{psutil.virtual_memory().percent}% used",
        "cpu": f"{psutil.cpu_percent(interval=0.4)}%",
        "uptime": f"{uptime // 3600}h {(uptime % 3600) // 60}m",
        "boot": datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S"),
    }
