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
from services.ui_helpers import render_lottie
from services.visualization_services import (
    bloch_evolution_animation,
    bloch_sphere,
    render_probability_echarts,
)
from utils import state as state_utils

from .components import render_circuit_canvas, render_gate_library, render_live_state_panel


def render_welcome_page() -> None:
    """Render the landing screen with hero content and quick stats."""
    st.markdown(
        """
        <div class=\"glass-card\" style=\"padding:40px;\">
            <h1 style=\"font-family:'Orbitron',sans-serif;font-size:2.8rem;color:#E0F7FA;letter-spacing:0.12em;\">Quantum Bloch Sphere Mission Control</h1>
            <p style=\"color:#8BD8FF;font-size:1.05rem;margin-top:0.5rem;\">Design, simulate, and visualize quantum circuits with cinematic clarity.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    hero_left, hero_right = st.columns([1.2, 0.8], gap="large")
    with hero_left:
        st.markdown(
            """
            <div class=\"glass-card\">
                <h2 style=\"font-family:'Orbitron',sans-serif;color:#00D4FF;\">Why Explorers Love This Lab</h2>
                <ul style=\"line-height:1.7;color:#E0F7FA;\">
                    <li>🎛️ <strong>IBM-inspired Composer</strong>: drag & drop gates with live QASM sync.</li>
                    <li>🪐 <strong>Immersive Bloch Spheres</strong>: animate pure state journeys in 3D.</li>
                    <li>⚡ <strong>Quantum Analytics</strong>: neon dashboards powered by Plotly & ECharts.</li>
                    <li>🛡️ <strong>Mission Health</strong>: monitor uptime, CPU, and memory at a glance.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.container():
            st.markdown('<div class="glow-button">', unsafe_allow_html=True)
            if st.button("Enter Circuit Builder", key="cta-builder", help="Jump straight into the designer"):
                st.session_state.sidebar_navigation = "Circuit Builder"
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    with hero_right:
        render_lottie("https://assets4.lottiefiles.com/packages/lf20_touohxv0.json", height=300)
        st.markdown(
            """
            <div class=\"glass-card\" style=\"margin-top:18px;\">
                <h3 style=\"color:#8BD8FF;\">Quantum Quick Stats</h3>
                <div style=\"display:flex;gap:20px;flex-wrap:wrap;\">
                    <div style=\"flex:1;min-width:120px;\">
                        <span style=\"color:#00F5FF;font-size:2rem;font-family:'Orbitron';\">3</span>
                        <p style=\"margin:0;color:#E0F7FA;\">Default Qubits</p>
                    </div>
                    <div style=\"flex:1;min-width:120px;\">
                        <span style=\"color:#FF8B94;font-size:2rem;font-family:'Orbitron';\">8</span>
                        <p style=\"margin:0;color:#E0F7FA;\">Timeline Steps</p>
                    </div>
                    <div style=\"flex:1;min-width:120px;\">
                        <span style=\"color:#FFE66D;font-size:2rem;font-family:'Orbitron';\">∞</span>
                        <p style=\"margin:0;color:#E0F7FA;\">Design Paths</p>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Active Qubits", st.session_state.n_qubits, help="Configured qubits in the builder")
    col_b.metric("Circuit Depth", st.session_state.depth, help="Timeline slots available")
    sim = state_utils.get_simulation()
    col_c.metric("Simulation", "Ready" if sim else "Awaiting Run")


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
        layout = st.columns([2.2, 1])
        with layout[0]:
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

        with layout[1]:
            simulator_mode = st.radio(
                "Simulator",
                options=["Statevector", "QASM"],
                horizontal=True,
                index=0 if st.session_state.simulator_mode == "statevector" else 1,
            )
            events["simulator_mode"] = simulator_mode.lower()

            if simulator_mode.lower() == "qasm":
                shots = st.slider(
                    "Shots",
                    min_value=256,
                    max_value=4096,
                    step=256,
                    value=int(st.session_state.get("shots", 1024)),
                )
                events["shots"] = int(shots)

            render_live_state_panel(simulation)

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

            st.markdown("### 🔄 Probability Flow")
            labels = list(simulation.probabilities.keys())
            values = [simulation.probabilities[label] for label in labels]
            render_probability_echarts(labels, values, key="probabilities-simulation-tab")

            bloch_tabs = st.tabs([f"Qubit {snap.qubit}" for snap in simulation.bloch_snapshots])
            paths = simulation.bloch_paths
            for tab, snapshot in zip(bloch_tabs, simulation.bloch_snapshots):
                with tab:
                    col_left, col_right = st.columns([1.1, 0.9])
                    with col_left:
                        st.markdown(f"Purity: `{snapshot.purity:.6f}`")
                        st.plotly_chart(
                            bloch_sphere(snapshot.vector, title="Final State"),
                            use_container_width=True,
                            key=f"builder-bloch-{snapshot.qubit}",
                        )
                    with col_right:
                        path = paths.get(snapshot.qubit, [])
                        if len(path) > 1:
                            animation = bloch_evolution_animation(path, title="Evolution")
                            st.plotly_chart(
                                animation,
                                use_container_width=True,
                                key=f"builder-evolution-{snapshot.qubit}",
                            )
                        else:
                            st.warning("Add more gates to see motion.")

            st.markdown("### 🔗 Entanglement Map")
            if simulation.entangled_pairs:
                st.success(" • ".join([f"q[{a}] ⟷ q[{b}]" for a, b in simulation.entangled_pairs]))
            else:
                st.info("No entangled pairs detected in the last run.")

    return events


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

    st.markdown("### 🔄 Probability Flow")
    labels = list(simulation.probabilities.keys())
    values = [simulation.probabilities[label] for label in labels]
    render_probability_echarts(labels, values, key="probabilities-analytics")

    bloch_tabs = st.tabs([f"Qubit {snap.qubit}" for snap in simulation.bloch_snapshots])
    for tab, snapshot in zip(bloch_tabs, simulation.bloch_snapshots):
        with tab:
            col_left, col_right = st.columns([1.1, 0.9])
            with col_left:
                st.markdown(f"Purity: `{snapshot.purity:.6f}`")
                st.plotly_chart(
                    bloch_sphere(snapshot.vector, title="Final State"),
                    use_container_width=True,
                    key=f"analytics-bloch-{snapshot.qubit}",
                )
            with col_right:
                path = simulation.bloch_paths.get(snapshot.qubit, [])
                if len(path) > 1:
                    animation = bloch_evolution_animation(path, title="Evolution")
                    st.plotly_chart(
                        animation,
                        use_container_width=True,
                        key=f"analytics-evolution-{snapshot.qubit}",
                    )
                else:
                    st.warning("Add more gates to see motion.")

    st.markdown("### 🔗 Entanglement Map")
    if simulation.entangled_pairs:
        st.success(" • ".join([f"q[{a}] ⟷ q[{b}]" for a, b in simulation.entangled_pairs]))
    else:
        st.info("No entangled pairs detected in the last run.")


def render_health_page(stats: Dict[str, str]) -> None:
    """Display environment metrics and diagnostics for the Streamlit node."""
    st.markdown("## 🩺 System Health")
    health_cols = st.columns(3)
    health_cols[0].metric("CPU", stats["cpu"])
    health_cols[1].metric("Memory", stats["memory"])
    health_cols[2].metric("Uptime", stats["uptime"])

    st.markdown("### Diagnostics")
    diag_cols = st.columns(2)
    with diag_cols[0]:
        st.markdown(
            f"""
            <div class=\"glass-card\">
                <h4 style='color:#00D4FF;'>Platform</h4>
                <p>{stats['platform']}</p>
                <h4 style='color:#00D4FF;'>Python</h4>
                <p>{stats['python']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with diag_cols[1]:
        st.markdown(
            f"""
            <div class=\"glass-card\">
                <h4 style='color:#FFE66D;'>Boot Time</h4>
                <p>{stats['boot']}</p>
                <h4 style='color:#FFE66D;'>Streamlit Node</h4>
                <p>Healthy ✅</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Guidance")
    st.info("Ensure `streamlit run app.py` uses the included requirements for the full neon experience.")
