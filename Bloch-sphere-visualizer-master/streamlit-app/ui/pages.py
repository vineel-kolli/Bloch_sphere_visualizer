"""High-level page renderers for the Streamlit quantum lab."""
from __future__ import annotations

import math
from typing import Any, Dict, Optional, Tuple

import streamlit as st

from services.quantum_services import (
    ERASE,
    SINGLE_GATES,
    TWO_QUBIT_GATES,
    gate_palette,
    summarise_circuit,
)
from services.simulation_service import SimulationResult
from services.visualization_services import (
    bloch_evolution_animation,
    bloch_sphere,
    render_probability_echarts,
)
from .components import render_circuit_canvas, render_gate_library


def _render_qubit_tabs(
    simulation: SimulationResult,
    *,
    key_prefix: str,
    card_title_prefix: str,
) -> None:
    labels = list(simulation.probabilities.keys())
    values = [simulation.probabilities[label] for label in labels]
    bloch_tabs = st.tabs([f"Qubit {snap.qubit}" for snap in simulation.bloch_snapshots])
    for tab, snapshot in zip(bloch_tabs, simulation.bloch_snapshots):
        with tab:
            st.markdown(
                f"""
                <div class=\"glass-card\" style=\"padding:24px;\">
                    <h4 style='color:#00D4FF;'>{card_title_prefix} Qubit {snapshot.qubit}</h4>
                """,
                unsafe_allow_html=True,
            )
            prob_col, bloch_col = st.columns([1.1, 0.9], gap="large")
            with prob_col:
                st.markdown("**Probability Landscape**")
                if labels:
                    render_probability_echarts(
                        labels,
                        values,
                        key=f"{key_prefix}-prob-tab-{snapshot.qubit}",
                    )
                else:
                    st.warning("No measurement outcomes available.")
                if simulation.simulator == "qasm" and simulation.counts:
                    st.caption(
                        f"QASM simulator • {sum(simulation.counts.values())} shots"
                    )
                else:
                    st.caption("Statevector simulator • Analytic probabilities")

            with bloch_col:
                st.markdown("**Bloch Sphere**")
                st.plotly_chart(
                    bloch_sphere(snapshot.vector, title="Final State"),
                    use_container_width=True,
                    key=f"{key_prefix}-bloch-{snapshot.qubit}",
                )
                st.caption(f"Purity: {snapshot.purity:.6f}")
                path = simulation.bloch_paths.get(snapshot.qubit, [])
                if len(path) > 1:
                    st.markdown("**Evolution**")
                    animation = bloch_evolution_animation(path, title="Evolution")
                    st.plotly_chart(
                        animation,
                        use_container_width=True,
                        key=f"{key_prefix}-evolution-{snapshot.qubit}",
                    )
                else:
                    st.info("Add more gates to see motion.")

            st.markdown("</div>", unsafe_allow_html=True)


def _render_entanglement_map(simulation: SimulationResult) -> None:
    st.markdown("### 🔗 Entanglement Map")
    if simulation.entangled_pairs:
        st.success(" • ".join([f"q[{a}] ⟷ q[{b}]" for a, b in simulation.entangled_pairs]))
    else:
        st.info("No entangled pairs detected in the last run.")
def render_circuit_builder_page(simulation: Optional[SimulationResult]) -> Dict[str, Any]:
    """Render the circuit builder workspace and capture user interactions."""
    st.markdown("## 🛠️ Quantum Circuit Forge")
    st.write("Craft neon-lit circuits, regulate entanglement, and sync QASM in real time.")

    events: Dict[str, Any] = {}

    config_col1, config_col2, config_col3, config_col4 = st.columns([1.1, 1.1, 1.2, 0.9])
    with config_col1:
        n_qubits = st.number_input(
            "Qubits",
            min_value=1,
            max_value=8,
            value=int(st.session_state.n_qubits),
            step=1,
            help="Number of quantum bits in your circuit",
        )
    with config_col2:
        depth = st.number_input(
            "Circuit Depth",
            min_value=1,
            max_value=32,
            value=int(st.session_state.depth),
            step=1,
            help="Timeline steps for gate placement",
        )
    with config_col3:
        selected_gate = st.selectbox(
            "Toolbar Gate",
            SINGLE_GATES + TWO_QUBIT_GATES + [ERASE],
            index=(SINGLE_GATES + TWO_QUBIT_GATES + [ERASE]).index(st.session_state.selected_gate),
            help="Primary gate for direct placement",
        )
    with config_col4:
        angle = st.slider(
            "Rotation",
            min_value=-2 * math.pi,
            max_value=2 * math.pi,
            value=float(st.session_state.angle),
            step=0.05,
            help="Angle for RX/RY/RZ gates",
        )

    events.update({
        "n_qubits": int(n_qubits),
        "depth": int(depth),
        "selected_gate": selected_gate,
        "angle": float(angle),
    })

    palette = gate_palette()
    gate_change = render_gate_library(palette, selected_gate)
    if gate_change:
        events["gate_change"] = gate_change

    builder_tab, circuit_tab, simulation_tab = st.tabs([
        "Designer",
        "Quantum Code",
        "Simulation",
    ])

    with builder_tab:
        if st.session_state.pending_twoq_gate:
            step = "target" if st.session_state.pending_control else "control"
            st.info(f"Place {step} qubit for {st.session_state.pending_twoq_gate}")

        clicked_cell: Optional[Tuple[int, int]] = None
        for r in range(st.session_state.n_qubits):
            row_cols = st.columns(st.session_state.depth + 1)
            row_cols[0].markdown(
                f"<span style='font-family:Orbitron;color:#8BD8FF;'>q[{r}]</span>",
                unsafe_allow_html=True,
            )
            for c in range(st.session_state.depth):
                cell = st.session_state.grid[r][c]
                label = "○"
                gate = cell.get("gate")
                if gate:
                    if cell.get("role") == "single":
                        if gate in {"RX", "RY", "RZ"}:
                            angle_val = cell.get("param") or 0.0
                            label = f"{gate}\n({angle_val:.2f})"
                        else:
                            label = gate
                    elif cell.get("role") == "control":
                        label = "●"
                    elif cell.get("role") == "target":
                        if gate == "CX":
                            label = "⊕"
                        elif gate == "CZ":
                            label = "CZ"
                        elif gate == "SWAP":
                            label = "⟷"
                if row_cols[c + 1].button(label, key=f"grid-{r}-{c}", use_container_width=True):
                    clicked_cell = (r, c)

        render_circuit_canvas(st.session_state.grid, st.session_state.n_qubits, st.session_state.depth)

        action_cols = st.columns(4)
        if action_cols[0].button("Repair Links", use_container_width=True):
            events["repair"] = True
        if action_cols[1].button("Clear", use_container_width=True):
            events["clear"] = True
        if action_cols[2].button("Sync QASM", use_container_width=True):
            events["sync"] = True
        if action_cols[3].button("Copy Stats", use_container_width=True):
            events["stats"] = summarise_circuit(st.session_state.grid)

        if clicked_cell:
            events["cell_click"] = clicked_cell

    with circuit_tab:
        st.markdown("#### 🧾 OpenQASM 2.0")
        st.code(st.session_state.qasm, language="qasm")
        st.markdown("#### ✍️ Override")
        custom_text = st.text_area(
            "Custom QASM",
            value=st.session_state.get("custom_qasm_text", st.session_state.qasm),
            height=220,
        )
        enable_custom = st.toggle(
            "Use custom QASM",
            value=st.session_state.get("custom_qasm_enabled", False),
        )
        events["custom_qasm"] = custom_text
        events["custom_enabled"] = enable_custom

    with simulation_tab:
        st.markdown("#### 🚀 Live Simulation")
        if not simulation:
            st.info("Interact with the circuit or enable custom QASM to run a simulation.")
        else:
            top_cards = st.columns(3)
            top_cards[0].metric("States", len(simulation.probabilities))
            top_cards[1].metric("Entangled Pairs", len(simulation.entangled_pairs))
            peak = max(simulation.probabilities.values()) if simulation.probabilities else 0
            top_cards[2].metric("Peak Probability", f"{peak:.3f}")
            _render_qubit_tabs(
                simulation,
                key_prefix="builder",
                card_title_prefix="Quantum State •",
            )
            _render_entanglement_map(simulation)

    return events


def render_simulation_page(simulation: Optional[SimulationResult]) -> None:
    """Dedicated simulation view with per-qubit insights."""
    st.markdown("## 🚀 Mission Simulation Bay")
    if not simulation:
        st.info("Run or modify a circuit to populate live simulation data.")
        return

    top_cards = st.columns(3)
    mode_label = "QASM" if simulation.simulator == "qasm" else "Statevector"
    top_cards[0].metric("Active Mode", mode_label)
    top_cards[1].metric("Tracked States", len(simulation.probabilities))
    peak = max(simulation.probabilities.values()) if simulation.probabilities else 0
    top_cards[2].metric("Peak Probability", f"{peak:.3f}")

    _render_qubit_tabs(
        simulation,
        key_prefix="simulation",
        card_title_prefix="Live State •",
    )
    _render_entanglement_map(simulation)


def render_analytics_page(simulation: Optional[SimulationResult]) -> None:
    """Show post-simulation analytics including probabilities and Bloch paths."""
    st.markdown("## 📈 Quantum Analytics Deck")
    if not simulation:
        st.info("Run or modify a circuit to populate analytics.")
        return

    top_cards = st.columns(3)
    top_cards[0].metric("States Tracked", len(simulation.probabilities))
    top_cards[1].metric("Entangled Pairs", len(simulation.entangled_pairs))
    peak = max(simulation.probabilities.values()) if simulation.probabilities else 0
    top_cards[2].metric("Peak Probability", f"{peak:.3f}")
    _render_qubit_tabs(
        simulation,
        key_prefix="analytics",
        card_title_prefix="Insights •",
    )
    _render_entanglement_map(simulation)
