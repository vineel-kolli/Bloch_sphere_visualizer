"""Streamlit entrypoint for the Quantum Bloch Sphere visualizer."""
from __future__ import annotations

from contextlib import nullcontext
from typing import Any, Dict, Optional

import streamlit as st

from services.quantum_services import (
    ERASE,
    SINGLE_GATES,
    TWO_QUBIT_GATES,
    clear_cell,
    init_grid,
    place_single,
    place_two_qubit,
    truncate_grid,
)
from services.simulation_service import SimulationResult, simulate_grid
from services.ui_helpers import inject_global_styles, sidebar_navigation
from ui.components import render_live_state_panel
from ui.pages import (
    render_analytics_page,
    render_circuit_builder_page,
    render_simulation_page,
)
from utils.state import (
    ensure_session_state,
    get_custom_qasm,
    get_shots,
    get_simulation,
    get_simulator_mode,
    set_custom_qasm,
    set_shots,
    set_simulation,
    set_simulator_mode,
    update_qasm_from_grid,
)


# ---------------------------------------------------------------------------
# Streamlit configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Quantum Bloch Sphere Lab",
    page_icon="🌀",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_styles()
ensure_session_state()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def notify(message: str, icon: Optional[str] = None) -> None:
    """Display a toast-style notification with an optional icon."""
    if hasattr(st, "toast"):
        st.toast(message, icon=icon)
    else:
        st.info(f"{icon + ' ' if icon else ''}{message}")


def _simulation_context(force: bool):
    return st.spinner("Updating quantum state...") if force else nullcontext()


def refresh_simulation(force: bool = False) -> None:
    """Recompute the backend simulation unless the cache key is unchanged."""
    custom_qasm = get_custom_qasm()
    qasm_source = custom_qasm or st.session_state.qasm
    simulator = get_simulator_mode()
    shots = get_shots()
    cache_key = (qasm_source, simulator, shots)

    if not force and st.session_state.get("last_sim_key") == cache_key:
        return

    with _simulation_context(force):
        try:
            result = simulate_grid(
                st.session_state.grid,
                simulator=simulator,
                custom_qasm=custom_qasm,
                shots=shots,
            )
            set_simulation(result)
            st.session_state.last_sim_key = cache_key
            st.session_state.pop("last_sim_error", None)
        except Exception as exc:  # pylint: disable=broad-except
            set_simulation(None)
            st.session_state.last_sim_error = str(exc)


def render_mission_telemetry(simulation: Optional[SimulationResult]) -> Dict[str, Any]:
    """Render simulator controls and live telemetry in the sidebar."""

    events: Dict[str, Any] = {}
    with st.sidebar:
        st.markdown("### 🛰️ Mission Telemetry")
        simulator_mode_sidebar = st.radio(
            "Simulator",
            options=["Statevector", "QASM"],
            index=0 if get_simulator_mode() == "statevector" else 1,
            key="telemetry-simulator-mode",
        )
        events["simulator_mode"] = simulator_mode_sidebar.lower()

        if simulator_mode_sidebar.lower() == "qasm":
            shots_sidebar = st.slider(
                "Shots",
                min_value=256,
                max_value=4096,
                step=256,
                value=get_shots(),
                key="telemetry-shots",
            )
            events["shots"] = int(shots_sidebar)

        render_live_state_panel(simulation, compact=True, key_namespace="sidebar-live")

    return events


def handle_grid_click(row: int, col: int) -> None:
    """Handle user interaction with the circuit matrix and rerun Streamlit."""
    selected = st.session_state.selected_gate
    angle = st.session_state.angle
    grid = st.session_state.grid

    if selected == ERASE:
        clear_cell(grid, row, col)
    elif selected in SINGLE_GATES:
        param = angle if selected in {"RX", "RY", "RZ"} else None
        place_single(grid, row, col, selected, param)
        st.session_state.pending_twoq_gate = None
        st.session_state.pending_control = None
    elif selected in TWO_QUBIT_GATES:
        if st.session_state.pending_twoq_gate != selected:
            st.session_state.pending_twoq_gate = selected
            st.session_state.pending_control = None

        if st.session_state.pending_control is None:
            st.session_state.pending_control = (row, col)
            clear_cell(grid, row, col)
            grid[row][col] = {
                "gate": selected,
                "param": None,
                "role": "control",
                "pair": None,
            }
            notify("Select the target qubit", icon="🧬")
            update_qasm_from_grid()
            refresh_simulation(force=True)
            st.rerun()
            return

        ctrl_row, ctrl_col = st.session_state.pending_control
        if ctrl_col == col and ctrl_row != row:
            place_two_qubit(grid, ctrl_row, row, col, st.session_state.pending_twoq_gate)
            st.session_state.pending_twoq_gate = None
            st.session_state.pending_control = None
        else:
            clear_cell(grid, ctrl_row, ctrl_col)
            st.session_state.pending_control = (row, col)
            grid[row][col] = {
                "gate": selected,
                "param": None,
                "role": "control",
                "pair": None,
            }
            notify("Select the target qubit", icon="🧬")
            update_qasm_from_grid()
            refresh_simulation(force=True)
            st.rerun()
            return

    update_qasm_from_grid()
    refresh_simulation(force=True)
    st.rerun()


def apply_dimension_change(qubits: int, depth: int) -> None:
    """Resize the circuit grid and restart the app run when dimensions shift."""
    if qubits == st.session_state.n_qubits and depth == st.session_state.depth:
        return

    st.session_state.n_qubits = int(qubits)
    st.session_state.depth = int(depth)
    st.session_state.grid = truncate_grid(st.session_state.grid, qubits, depth)
    st.session_state.pending_twoq_gate = None
    st.session_state.pending_control = None
    update_qasm_from_grid()
    notify("Circuit grid recalibrated", icon="🧮")
    refresh_simulation(force=True)
    st.rerun()


def repair_links() -> None:
    """Rebuild multi-qubit connections to ensure consistent grid structure."""
    st.session_state.grid = truncate_grid(
        st.session_state.grid,
        st.session_state.n_qubits,
        st.session_state.depth,
    )
    update_qasm_from_grid()
    notify("Two-qubit links repaired", icon="🪐")
    refresh_simulation(force=True)


def clear_circuit() -> None:
    """Reset the circuit grid to a blank slate."""
    st.session_state.grid = init_grid(st.session_state.n_qubits, st.session_state.depth)
    st.session_state.pending_twoq_gate = None
    st.session_state.pending_control = None
    update_qasm_from_grid()
    notify("Circuit cleared", icon="🧹")
    refresh_simulation(force=True)


def sync_qasm() -> None:
    """Regenerate the OpenQASM representation from the grid."""
    update_qasm_from_grid()
    notify("QASM regenerated", icon="📄")
    refresh_simulation(force=True)


# ---------------------------------------------------------------------------
# Initial simulation to populate dashboards
# ---------------------------------------------------------------------------
refresh_simulation(force=False)


# ---------------------------------------------------------------------------
# Page routing
# ---------------------------------------------------------------------------
page = sidebar_navigation()
simulation = get_simulation()
telemetry_events = render_mission_telemetry(simulation)

if page == "Circuit Builder":
    builder_events = render_circuit_builder_page(simulation)

    apply_dimension_change(builder_events["n_qubits"], builder_events["depth"])

    if builder_events["selected_gate"] != st.session_state.selected_gate:
        st.session_state.selected_gate = builder_events["selected_gate"]

    if "gate_change" in builder_events:
        st.session_state.selected_gate = builder_events["gate_change"]
        notify(f"Selected {builder_events['gate_change']}", icon="🎯")

    if builder_events["angle"] != st.session_state.angle:
        st.session_state.angle = builder_events["angle"]

    if "cell_click" in builder_events:
        handle_grid_click(*builder_events["cell_click"])

    if builder_events.get("repair"):
        repair_links()

    if builder_events.get("clear"):
        clear_circuit()

    if builder_events.get("sync"):
        sync_qasm()

    if builder_events.get("stats"):
        summary = builder_events["stats"]
        notify(
            f"{summary['total_gates']} gates • {summary['entangling_gates']} entangling",
            icon="📊",
        )

    prev_enabled = st.session_state.get("custom_qasm_enabled", False)
    prev_text = st.session_state.get("custom_qasm_text", st.session_state.qasm)
    new_text = builder_events.get("custom_qasm", prev_text)
    new_enabled = builder_events.get("custom_enabled", False)
    set_custom_qasm(new_text, new_enabled)

    if new_enabled:
        if (not prev_enabled) or (new_text != prev_text):
            refresh_simulation(force=True)
    elif prev_enabled:
        update_qasm_from_grid()
        refresh_simulation(force=True)

    if st.session_state.get("last_sim_error"):
        st.error(f"Simulation error: {st.session_state.last_sim_error}")

elif page == "Simulation":
    if st.session_state.get("last_sim_error"):
        st.error(f"Simulation error: {st.session_state.last_sim_error}")
    render_simulation_page(simulation)

elif page == "Analytics":
    if st.session_state.get("last_sim_error"):
        st.error(f"Simulation error: {st.session_state.last_sim_error}")
    render_analytics_page(simulation)

else:
    st.error(f"Unknown page selection: {page}")

simulator_mode = telemetry_events.get("simulator_mode")
if simulator_mode and simulator_mode != get_simulator_mode():
    set_simulator_mode(simulator_mode)
    refresh_simulation(force=True)

if "shots" in telemetry_events:
    new_shots = int(telemetry_events["shots"])
    if new_shots != get_shots():
        set_shots(new_shots)
        if get_simulator_mode() == "qasm":
            refresh_simulation(force=True)

