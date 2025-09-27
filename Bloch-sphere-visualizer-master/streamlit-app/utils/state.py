"""Session-state utilities for the Streamlit quantum lab."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, Optional

import streamlit as st

from services.quantum_services import DEFAULT_DEPTH, DEFAULT_QUBITS, grid_to_qasm, init_grid
from services.simulation_service import SimulationResult


@dataclass
class SessionDefaults:
    n_qubits: int = DEFAULT_QUBITS
    depth: int = DEFAULT_DEPTH
    selected_gate: str = "H"
    angle: float = 1.0
    sidebar_navigation: str = "Circuit Builder"
    simulator_mode: str = "statevector"
    shots: int = 1024

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


DEFAULT_KEYS = SessionDefaults().to_dict()


def ensure_session_state() -> None:
    """Ensure important keys are present in Streamlit session state."""

    state = st.session_state
    defaults = SessionDefaults()

    for key, value in defaults.to_dict().items():
        state.setdefault(key, value)

    if "grid" not in state:
        state.grid = init_grid(defaults.n_qubits, defaults.depth)

    if "pending_twoq_gate" not in state:
        state.pending_twoq_gate = None

    if "pending_control" not in state:
        state.pending_control = None

    if "qasm" not in state:
        state.qasm = grid_to_qasm(state.grid)

    if "simulation" not in state:
        state.simulation = None

    if "custom_qasm_enabled" not in state:
        state.custom_qasm_enabled = False
    if "custom_qasm_text" not in state:
        state.custom_qasm_text = state.qasm


def update_qasm_from_grid() -> None:
    st.session_state.qasm = grid_to_qasm(st.session_state.grid)


def set_custom_qasm(text: str, enabled: bool) -> None:
    st.session_state.custom_qasm_enabled = enabled
    st.session_state.custom_qasm_text = text


def get_custom_qasm() -> Optional[str]:
    enabled = st.session_state.get("custom_qasm_enabled", False)
    if not enabled:
        return None
    return st.session_state.get("custom_qasm_text")


def set_simulation(result: Optional[SimulationResult]) -> None:
    st.session_state.simulation = result


def get_simulation() -> Optional[SimulationResult]:
    sim = st.session_state.get("simulation")
    return sim


def set_simulator_mode(mode: str) -> None:
    st.session_state.simulator_mode = mode.lower()


def get_simulator_mode() -> str:
    return st.session_state.get("simulator_mode", "statevector")


def get_shots() -> int:
    return int(st.session_state.get("shots", 1024))


def set_shots(shots: int) -> None:
    st.session_state.shots = max(1, shots)
