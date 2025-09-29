"""Reusable UI components for the Streamlit quantum lab."""
from __future__ import annotations

from typing import Dict, Optional

import streamlit as st

from services.simulation_service import SimulationResult
from services.visualization_services import (
    bloch_sphere,
    quantum_circuit_canvas,
    render_probability_echarts,
)


GatePalette = Dict[str, Dict[str, Dict[str, str]]]


def render_gate_library(palette: GatePalette, selected_gate: str) -> Optional[str]:
    """Render the gate palette and return the gate the user selects."""
    st.markdown("#### 🎨 Gate Library")
    gate_cols = st.columns(6)
    idx = 0
    change: Optional[str] = None
    for category, gates in palette.items():
        st.markdown(
            f"<small style='color:#8BD8FF;text-transform:uppercase;letter-spacing:0.15em;'>{category}</small>",
            unsafe_allow_html=True,
        )
        for gate_name, info in gates.items():
            col = gate_cols[idx % len(gate_cols)]
            with col:
                is_selected = selected_gate == gate_name
                button_label = info.get("symbol") or gate_name
                if st.button(
                    button_label,
                    key=f"palette-{gate_name}",
                    help=info.get("description", gate_name),
                    use_container_width=True,
                ):
                    change = gate_name
                if is_selected:
                    st.markdown(
                        "<div style='height:2px;background:linear-gradient(90deg,#00F5FF,#0072FF);border-radius:999px;margin-top:-10px;'></div>",
                        unsafe_allow_html=True,
                    )
            idx += 1
    return change


def render_live_state_panel(
    simulation: Optional[SimulationResult],
    *,
    compact: bool = False,
    key_namespace: str = "live",
) -> None:
    """Show a live simulation summary with probabilities and Bloch sphere."""

    key_prefix = key_namespace or "live"

    st.markdown("#### 🔴 Live Quantum State")
    if not simulation:
        st.info("Interact with the circuit to generate live simulation data.")
        return

    labels = list(simulation.probabilities.keys())
    values = [simulation.probabilities[label] for label in labels]

    if compact:
        st.markdown("**Probability Landscape**")
        if labels:
            render_probability_echarts(labels, values, key=f"{key_prefix}-probabilities")
        else:
            st.warning("No measurement outcomes available.")
        if simulation.simulator == "qasm" and simulation.counts:
            st.caption(f"QASM simulator • {sum(simulation.counts.values())} shots")
        else:
            st.caption("Statevector simulator • Analytic probabilities")

        st.markdown("**Global Mixed State**")
        if simulation.global_mixed_state and len(simulation.global_mixed_state) == 3:
            st.plotly_chart(
                bloch_sphere(simulation.global_mixed_state, title="Global Mixed State"),
                use_container_width=True,
                key=f"{key_prefix}-global-mixed-state",
            )
            st.caption(f"Global Purity: {simulation.global_mixed_purity:.6f}")
        else:
            st.warning("No global mixed state data available.")
        return

    left, right = st.columns([1.3, 1])
    with left:
        st.markdown("**Probability Landscape**")
        if labels:
            render_probability_echarts(labels, values, key=f"{key_prefix}-probabilities")
        else:
            st.warning("No measurement outcomes available.")
        if simulation.simulator == "qasm" and simulation.counts:
            st.caption(f"QASM simulator • {sum(simulation.counts.values())} shots")
        else:
            st.caption("Statevector simulator • Analytic probabilities")

    with right:
        st.markdown("**Global Mixed State**")
        if simulation.global_mixed_state and len(simulation.global_mixed_state) == 3:
            st.plotly_chart(
                bloch_sphere(simulation.global_mixed_state, title="Global Mixed State"),
                use_container_width=True,
                key=f"{key_prefix}-global-mixed-state",
            )
            st.caption(f"Global Purity: {simulation.global_mixed_purity:.6f}")
        else:
            st.warning("No global mixed state data available.")


def render_circuit_canvas(grid, n_qubits: int, depth: int) -> None:
    st.markdown("#### 🧊 Neon Canvas")
    fig = quantum_circuit_canvas(grid, n_qubits, depth)
    st.plotly_chart(
        fig,
        use_container_width=True,
        key=f"circuit-canvas-{n_qubits}-{depth}",
    )
