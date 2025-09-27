"""
Professional Quantum Circuit Composer - IBM Style
A comprehensive quantum circuit builder with advanced features
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit.quantum_info import partial_trace, DensityMatrix, Statevector
from qiskit.visualization import circuit_drawer
import matplotlib.pyplot as plt
import io
import base64
from typing import Dict, List, Tuple, Optional
import json

# Page configuration
st.set_page_config(
    page_title="IBM Quantum Circuit Composer",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional IBM-style UI
st.markdown("""
<style>
    .main > div {
        padding-top: 1rem;
    }
    
    .stSelectbox > div > div {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 4px;
    }
    
    .gate-palette {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
    
    .circuit-stats {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 15px;
        border-radius: 10px;
        color: white;
        margin: 10px 0;
    }
    
    .quantum-result {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
    
    .toolbar {
        background: #ffffff;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 10px;
        margin: 5px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .metric-card {
        background: white;
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #e9ecef;
        text-align: center;
        margin: 5px;
    }
    
    h1 {
        color: #1f4e79;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .gate-button {
        background: #007bff;
        color: white;
        border: none;
        padding: 8px 16px;
        border-radius: 6px;
        margin: 2px;
        cursor: pointer;
        transition: all 0.3s;
    }
    
    .gate-button:hover {
        background: #0056b3;
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'circuit' not in st.session_state:
    st.session_state.circuit = QuantumCircuit(4, 4)
    
if 'circuit_data' not in st.session_state:
    st.session_state.circuit_data = []
    
if 'qubit_count' not in st.session_state:
    st.session_state.qubit_count = 4
    
if 'classical_count' not in st.session_state:
    st.session_state.classical_count = 4

if 'simulation_results' not in st.session_state:
    st.session_state.simulation_results = None

# Quantum gate definitions with professional styling
QUANTUM_GATES = {
    "Pauli Gates": {
        "I": {"symbol": "I", "color": "#28a745", "description": "Identity gate"},
        "X": {"symbol": "X", "color": "#dc3545", "description": "Pauli-X (NOT) gate"},
        "Y": {"symbol": "Y", "color": "#ffc107", "description": "Pauli-Y gate"},
        "Z": {"symbol": "Z", "color": "#17a2b8", "description": "Pauli-Z gate"}
    },
    "Hadamard & Phase": {
        "H": {"symbol": "H", "color": "#6f42c1", "description": "Hadamard gate"},
        "S": {"symbol": "S", "color": "#20c997", "description": "Phase gate (π/2)"},
        "T": {"symbol": "T", "color": "#fd7e14", "description": "T gate (π/4)"},
        "Sdg": {"symbol": "S†", "color": "#6610f2", "description": "S dagger"},
        "Tdg": {"symbol": "T†", "color": "#e83e8c", "description": "T dagger"}
    },
    "Rotation Gates": {
        "RX": {"symbol": "RX", "color": "#dc3545", "description": "Rotation around X-axis"},
        "RY": {"symbol": "RY", "color": "#ffc107", "description": "Rotation around Y-axis"},
        "RZ": {"symbol": "RZ", "color": "#17a2b8", "description": "Rotation around Z-axis"},
        "U": {"symbol": "U", "color": "#495057", "description": "Universal single-qubit gate"}
    },
    "Two-Qubit Gates": {
        "CNOT": {"symbol": "⊕", "color": "#007bff", "description": "Controlled-X gate"},
        "CZ": {"symbol": "CZ", "color": "#6c757d", "description": "Controlled-Z gate"},
        "SWAP": {"symbol": "×", "color": "#28a745", "description": "SWAP gate"},
        "CRX": {"symbol": "CRX", "color": "#dc3545", "description": "Controlled rotation X"},
        "CRY": {"symbol": "CRY", "color": "#ffc107", "description": "Controlled rotation Y"},
        "CRZ": {"symbol": "CRZ", "color": "#17a2b8", "description": "Controlled rotation Z"}
    },
    "Multi-Qubit Gates": {
        "CCX": {"symbol": "CCX", "color": "#6f42c1", "description": "Toffoli gate"},
        "CSWAP": {"symbol": "C×", "color": "#20c997", "description": "Fredkin gate"}
    },
    "Measurements": {
        "Measure": {"symbol": "📏", "color": "#fd7e14", "description": "Measurement"},
        "Reset": {"symbol": "↺", "color": "#6c757d", "description": "Reset qubit to |0⟩"}
    }
}

def create_professional_circuit_visualization(circuit_data: List, qubit_count: int, depth: int = None):
    """Create IBM-style professional circuit visualization"""
    if not depth:
        depth = max([step["position"] for step in circuit_data], default=10) + 2
    
    fig = go.Figure()
    
    # Set background and grid
    fig.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        xaxis=dict(
            range=[-0.5, depth + 0.5],
            showgrid=True,
            gridcolor='#e9ecef',
            gridwidth=1,
            zeroline=False,
            showticklabels=True,
            title="Circuit Depth"
        ),
        yaxis=dict(
            range=[-0.5, qubit_count - 0.5],
            showgrid=True,
            gridcolor='#e9ecef',
            gridwidth=1,
            zeroline=False,
            showticklabels=True,
            tickvals=list(range(qubit_count)),
            ticktext=[f"q[{i}]" for i in range(qubit_count)],
            title="Qubits"
        ),
        height=max(400, qubit_count * 80),
        width=max(800, depth * 100),
        margin=dict(l=80, r=80, t=60, b=60),
        title=dict(
            text="🔬 Quantum Circuit Diagram",
            x=0.5,
            font=dict(size=20, color='#1f4e79')
        )
    )
    
    # Draw qubit lines
    for qubit in range(qubit_count):
        fig.add_shape(
            type="line",
            x0=-0.3, y0=qubit, x1=depth - 0.7, y1=qubit,
            line=dict(color="#343a40", width=2),
            layer="below"
        )
        
        # Qubit labels
        fig.add_annotation(
            x=-0.4, y=qubit,
            text=f"|0⟩",
            showarrow=False,
            font=dict(size=12, color='#495057'),
            bgcolor="white",
            bordercolor="#dee2e6",
            borderwidth=1
        )
    
    # Draw gates
    for gate_info in circuit_data:
        x_pos = gate_info["position"]
        y_pos = gate_info["qubit"]
        gate_type = gate_info["gate"]
        
        if gate_type in ["CNOT", "CZ", "SWAP", "CRX", "CRY", "CRZ"]:
            # Two-qubit gates
            control_qubit = gate_info["qubit"]
            target_qubit = gate_info.get("target_qubit", control_qubit + 1)
            
            # Control line
            fig.add_shape(
                type="line",
                x0=x_pos, y0=control_qubit,
                x1=x_pos, y1=target_qubit,
                line=dict(color="#007bff", width=3),
                layer="above"
            )
            
            # Control dot
            fig.add_scatter(
                x=[x_pos], y=[control_qubit],
                mode='markers',
                marker=dict(size=12, color='#007bff', symbol='circle'),
                showlegend=False,
                hoverinfo='text',
                hovertext=f"{gate_type} Control"
            )
            
            # Target gate
            if gate_type == "CNOT":
                fig.add_scatter(
                    x=[x_pos], y=[target_qubit],
                    mode='markers',
                    marker=dict(size=20, color='white', symbol='circle', line=dict(color='#007bff', width=3)),
                    showlegend=False,
                    hoverinfo='text',
                    hovertext=f"{gate_type} Target"
                )
                fig.add_scatter(
                    x=[x_pos], y=[target_qubit],
                    mode='markers',
                    marker=dict(size=8, color='#007bff', symbol='x'),
                    showlegend=False
                )
            elif gate_type == "SWAP":
                fig.add_scatter(
                    x=[x_pos], y=[target_qubit],
                    mode='markers',
                    marker=dict(size=15, color='#28a745', symbol='x'),
                    showlegend=False,
                    hoverinfo='text',
                    hovertext=f"{gate_type}"
                )
                fig.add_scatter(
                    x=[x_pos], y=[control_qubit],
                    mode='markers',
                    marker=dict(size=15, color='#28a745', symbol='x'),
                    showlegend=False
                )
        else:
            # Single-qubit gates
            gate_info_dict = None
            for category in QUANTUM_GATES.values():
                if gate_type in category:
                    gate_info_dict = category[gate_type]
                    break
            
            if gate_info_dict:
                color = gate_info_dict["color"]
                symbol = gate_info_dict["symbol"]
            else:
                color = "#6c757d"
                symbol = gate_type
            
            # Gate rectangle
            fig.add_shape(
                type="rect",
                x0=x_pos-0.3, y0=y_pos-0.25,
                x1=x_pos+0.3, y1=y_pos+0.25,
                fillcolor=color,
                line=dict(color="white", width=2),
                opacity=0.9
            )
            
            # Gate text
            fig.add_annotation(
                x=x_pos, y=y_pos,
                text=symbol,
                showarrow=False,
                font=dict(size=14, color='white', family="Arial Black"),
                bgcolor="rgba(0,0,0,0)"
            )
    
    return fig

def analyze_entanglement(circuit):
    """Analyze quantum entanglement in the circuit"""
    try:
        backend = _statevector_backend()
        result = _run_backend(circuit, backend)
        statevector = result.get_statevector()
        
        # Create density matrix
        rho = DensityMatrix(statevector)
        
        entanglement_info = {}
        n_qubits = circuit.num_qubits
        
        # Check pairwise entanglement
        for i in range(n_qubits):
            for j in range(i+1, n_qubits):
                # Trace out all qubits except i and j
                qubits_to_trace = [k for k in range(n_qubits) if k not in [i, j]]
                if qubits_to_trace:
                    reduced_rho = partial_trace(rho, qubits_to_trace)
                else:
                    reduced_rho = rho
                
                # Calculate concurrence (simplified measure)
                eigenvals = np.linalg.eigvals(reduced_rho.data)
                purity = np.sum(eigenvals**2).real
                entanglement_info[f"q{i}-q{j}"] = {
                    "purity": purity,
                    "entangled": purity < 0.99
                }
        
        return entanglement_info
    except Exception as e:
        st.warning(f"Entanglement analysis failed: {str(e)}")
        return {}

def simulate_circuit(circuit):
    """Simulate quantum circuit and return comprehensive results"""
    try:
        # Statevector simulation
        backend_sv = _statevector_backend()
        result_sv = _run_backend(circuit, backend_sv)
        statevector = result_sv.get_statevector()
        
        # Probability distribution
        probabilities = np.abs(statevector)**2
        
        # Measurement simulation if circuit has measurements
        if circuit.num_clbits > 0:
            backend_qasm = _qasm_backend()
            result_qasm = _run_backend(circuit, backend_qasm, shots=1024)
            counts = result_qasm.get_counts()
        else:
            counts = {}
            
        return {
            "statevector": statevector,
            "probabilities": probabilities,
            "measurement_counts": counts,
            "entanglement": analyze_entanglement(circuit)
        }
    except Exception as e:
        st.error(f"Simulation failed: {str(e)}")
        return None

def create_bloch_sphere_3d(statevector, qubit_index=0):
    """Create 3D Bloch sphere visualization"""
    # Extract single qubit state
    n_qubits = int(np.log2(len(statevector)))
    
    if qubit_index >= n_qubits:
        return go.Figure()
    
    # Trace out other qubits
    if n_qubits > 1:
        qubits_to_trace = [i for i in range(n_qubits) if i != qubit_index]
        rho = DensityMatrix(statevector)
        reduced_rho = partial_trace(rho, qubits_to_trace)
        rho_matrix = reduced_rho.data
    else:
        rho_matrix = np.outer(statevector, np.conj(statevector))
    
    # Calculate Bloch vector
    x = 2 * np.real(rho_matrix[0, 1])
    y = 2 * np.imag(rho_matrix[1, 0])
    z = np.real(rho_matrix[0, 0]) - np.real(rho_matrix[1, 1])
    
    # Create Bloch sphere
    u = np.linspace(0, 2 * np.pi, 50)
    v = np.linspace(0, np.pi, 50)
    sphere_x = np.outer(np.cos(u), np.sin(v))
    sphere_y = np.outer(np.sin(u), np.sin(v))
    sphere_z = np.outer(np.ones(np.size(u)), np.cos(v))
    
    fig = go.Figure()
    
    # Add sphere surface
    fig.add_surface(
        x=sphere_x, y=sphere_y, z=sphere_z,
        opacity=0.3,
        colorscale='Blues',
        showscale=False
    )
    
    # Add state vector
    fig.add_scatter3d(
        x=[0, x], y=[0, y], z=[0, z],
        mode='lines+markers',
        line=dict(color='red', width=8),
        marker=dict(size=[0, 10], color=['red', 'red']),
        name=f'Qubit {qubit_index} State'
    )
    
    # Add coordinate axes
    axis_length = 1.2
    
    # X-axis
    fig.add_scatter3d(
        x=[-axis_length, axis_length], y=[0, 0], z=[0, 0],
        mode='lines',
        line=dict(color='black', width=4),
        showlegend=False
    )
    
    # Y-axis
    fig.add_scatter3d(
        x=[0, 0], y=[-axis_length, axis_length], z=[0, 0],
        mode='lines',
        line=dict(color='black', width=4),
        showlegend=False
    )
    
    # Z-axis
    fig.add_scatter3d(
        x=[0, 0], y=[0, 0], z=[-axis_length, axis_length],
        mode='lines',
        line=dict(color='black', width=4),
        showlegend=False
    )
    
    # Add labels
    fig.add_scatter3d(
        x=[axis_length], y=[0], z=[0],
        mode='text',
        text=['X'],
        textfont=dict(size=16),
        showlegend=False
    )
    
    fig.add_scatter3d(
        x=[0], y=[axis_length], z=[0],
        mode='text',
        text=['Y'],
        textfont=dict(size=16),
        showlegend=False
    )
    
    fig.add_scatter3d(
        x=[0], y=[0], z=[axis_length],
        mode='text',
        text=['|0⟩'],
        textfont=dict(size=16),
        showlegend=False
    )
    
    fig.add_scatter3d(
        x=[0], y=[0], z=[-axis_length],
        mode='text',
        text=['|1⟩'],
        textfont=dict(size=16),
        showlegend=False
    )
    
    fig.update_layout(
        scene=dict(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            aspectmode='cube'
        ),
        title=f"Bloch Sphere - Qubit {qubit_index}",
        height=500,
        width=500
    )
    
    return fig

# Main Application Header
st.markdown("""
<h1>⚛️ IBM Quantum Circuit Composer</h1>
<div style='text-align: center; margin-bottom: 2rem;'>
    <p style='font-size: 1.2rem; color: #6c757d;'>Professional Quantum Circuit Builder & Simulator</p>
</div>
""", unsafe_allow_html=True)

# Sidebar - Circuit Configuration
with st.sidebar:
    st.markdown("### 🔧 Circuit Configuration")
    
    # Circuit size controls
    new_qubit_count = st.slider("Number of Qubits", 1, 10, st.session_state.qubit_count)
    new_classical_count = st.slider("Classical Bits", 0, 10, st.session_state.classical_count)
    
    if new_qubit_count != st.session_state.qubit_count or new_classical_count != st.session_state.classical_count:
        st.session_state.qubit_count = new_qubit_count
        st.session_state.classical_count = new_classical_count
        st.session_state.circuit = QuantumCircuit(new_qubit_count, new_classical_count)
        st.session_state.circuit_data = []
    
    st.markdown("---")
    
    # Gate Palette
    st.markdown("### 🎯 Quantum Gate Palette")
    
    selected_category = st.selectbox(
        "Gate Category",
        list(QUANTUM_GATES.keys()),
        key="gate_category"
    )
    
    gates_in_category = QUANTUM_GATES[selected_category]
    
    for gate_name, gate_info in gates_in_category.items():
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"""
            <div style='background: {gate_info['color']}; color: white; padding: 8px; border-radius: 4px; margin: 2px 0;'>
                <strong>{gate_info['symbol']}</strong> - {gate_info['description']}
            </div>
            """, unsafe_allow_html=True)
        with col2:
            if st.button("Add", key=f"add_{gate_name}", help=f"Add {gate_name} gate"):
                # Simple gate addition logic - add to first available position
                position = len([g for g in st.session_state.circuit_data if g["qubit"] == 0])
                st.session_state.circuit_data.append({
                    "gate": gate_name,
                    "qubit": 0,
                    "position": position,
                    "params": None
                })
    
    st.markdown("---")
    
    # Circuit Operations
    st.markdown("### ⚙️ Circuit Operations")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear Circuit", help="Clear all gates from circuit"):
            st.session_state.circuit = QuantumCircuit(st.session_state.qubit_count, st.session_state.classical_count)
            st.session_state.circuit_data = []
            st.session_state.simulation_results = None
    
    with col2:
        if st.button("🎲 Random Circuit", help="Generate random quantum circuit"):
            st.session_state.circuit_data = []
            gates = ["H", "X", "Y", "Z", "RX", "RY", "RZ", "CNOT"]
            for _ in range(np.random.randint(5, 15)):
                gate = np.random.choice(gates)
                qubit = np.random.randint(0, st.session_state.qubit_count)
                position = np.random.randint(0, 10)
                st.session_state.circuit_data.append({
                    "gate": gate,
                    "qubit": qubit,
                    "position": position,
                    "params": np.random.uniform(0, 2*np.pi) if gate.startswith("R") else None
                })

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 🔬 Circuit Visualization")
    
    # Create and display circuit
    if st.session_state.circuit_data:
        # Rebuild quantum circuit from data
        circuit = QuantumCircuit(st.session_state.qubit_count, st.session_state.classical_count)
        
        # Sort gates by position
        sorted_gates = sorted(st.session_state.circuit_data, key=lambda x: x["position"])
        
        for gate_info in sorted_gates:
            gate = gate_info["gate"]
            qubit = gate_info["qubit"]
            params = gate_info.get("params")
            
            try:
                if gate == "H":
                    circuit.h(qubit)
                elif gate == "X":
                    circuit.x(qubit)
                elif gate == "Y":
                    circuit.y(qubit)
                elif gate == "Z":
                    circuit.z(qubit)
                elif gate == "S":
                    circuit.s(qubit)
                elif gate == "T":
                    circuit.t(qubit)
                elif gate == "Sdg":
                    circuit.sdg(qubit)
                elif gate == "Tdg":
                    circuit.tdg(qubit)
                elif gate == "RX" and params:
                    circuit.rx(params, qubit)
                elif gate == "RY" and params:
                    circuit.ry(params, qubit)
                elif gate == "RZ" and params:
                    circuit.rz(params, qubit)
                elif gate == "CNOT" and qubit + 1 < st.session_state.qubit_count:
                    circuit.cx(qubit, qubit + 1)
                elif gate == "Measure":
                    if qubit < st.session_state.classical_count:
                        circuit.measure(qubit, qubit)
            except Exception as e:
                st.warning(f"Could not add gate {gate}: {str(e)}")
        
        st.session_state.circuit = circuit
        
        # Display professional circuit visualization
        circuit_fig = create_professional_circuit_visualization(
            st.session_state.circuit_data, 
            st.session_state.qubit_count
        )
        st.plotly_chart(circuit_fig, use_container_width=True)
    else:
        st.info("🎯 Add quantum gates from the sidebar to build your circuit!")
    
    # Circuit Statistics
    if st.session_state.circuit_data:
        st.markdown("### 📊 Circuit Statistics")
        
        col1_stats, col2_stats, col3_stats, col4_stats = st.columns(4)
        
        with col1_stats:
            st.markdown(f"""
            <div class='metric-card'>
                <h3 style='color: #007bff; margin: 0;'>{len(st.session_state.circuit_data)}</h3>
                <p style='margin: 0; color: #6c757d;'>Total Gates</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2_stats:
            depth = max([g["position"] for g in st.session_state.circuit_data], default=0) + 1
            st.markdown(f"""
            <div class='metric-card'>
                <h3 style='color: #28a745; margin: 0;'>{depth}</h3>
                <p style='margin: 0; color: #6c757d;'>Circuit Depth</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3_stats:
            two_qubit_gates = len([g for g in st.session_state.circuit_data if g["gate"] in ["CNOT", "CZ", "SWAP"]])
            st.markdown(f"""
            <div class='metric-card'>
                <h3 style='color: #ffc107; margin: 0;'>{two_qubit_gates}</h3>
                <p style='margin: 0; color: #6c757d;'>2-Qubit Gates</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4_stats:
            measurements = len([g for g in st.session_state.circuit_data if g["gate"] == "Measure"])
            st.markdown(f"""
            <div class='metric-card'>
                <h3 style='color: #dc3545; margin: 0;'>{measurements}</h3>
                <p style='margin: 0; color: #6c757d;'>Measurements</p>
            </div>
            """, unsafe_allow_html=True)

with col2:
    st.markdown("### 🎯 Circuit Controls")
    
    # Simulation controls
    if st.button("🚀 Run Simulation", help="Execute quantum circuit simulation"):
        if st.session_state.circuit_data:
            with st.spinner("Running quantum simulation..."):
                results = simulate_circuit(st.session_state.circuit)
                st.session_state.simulation_results = results
        else:
            st.warning("Add gates to the circuit first!")
    
    # Display simulation results
    if st.session_state.simulation_results:
        st.markdown("### 📈 Simulation Results")
        
        results = st.session_state.simulation_results
        
        # Probability distribution
        if len(results["probabilities"]) <= 16:  # Only show for small circuits
            states = [f"|{bin(i)[2:].zfill(st.session_state.qubit_count)}⟩" for i in range(len(results["probabilities"]))]
            prob_df = pd.DataFrame({
                "State": states,
                "Probability": results["probabilities"]
            })
            
            prob_fig = px.bar(
                prob_df, 
                x="State", 
                y="Probability",
                title="State Probability Distribution",
                color="Probability",
                color_continuous_scale="viridis"
            )
            prob_fig.update_layout(height=300)
            st.plotly_chart(prob_fig, use_container_width=True)
        
        # Measurement results
        if results["measurement_counts"]:
            st.markdown("**Measurement Counts:**")
            counts_df = pd.DataFrame(list(results["measurement_counts"].items()), columns=["State", "Count"])
            st.dataframe(counts_df, use_container_width=True)
        
        # Entanglement information
        if results["entanglement"]:
            st.markdown("**Entanglement Analysis:**")
            for pair, info in results["entanglement"].items():
                if info["entangled"]:
                    st.success(f"🔗 {pair}: Entangled (Purity: {info['purity']:.3f})")
                else:
                    st.info(f"➖ {pair}: Separable (Purity: {info['purity']:.3f})")

# Bottom section - Bloch Spheres and Advanced Analysis
if st.session_state.simulation_results:
    st.markdown("---")
    st.markdown("### 🌐 Bloch Sphere Visualization")
    
    # Create columns for Bloch spheres
    num_cols = min(4, st.session_state.qubit_count)
    cols = st.columns(num_cols)
    
    for i in range(min(num_cols, st.session_state.qubit_count)):
        with cols[i]:
            bloch_fig = create_bloch_sphere_3d(st.session_state.simulation_results["statevector"], i)
            st.plotly_chart(bloch_fig, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6c757d; margin-top: 2rem;'>
    <p>⚛️ Professional Quantum Circuit Composer | Built with Streamlit & Qiskit</p>
    <p>Experience quantum computing with IBM-level professional tools</p>
</div>
""", unsafe_allow_html=True)

def _statevector_backend() -> AerSimulator:
    return AerSimulator(method="statevector")


def _qasm_backend() -> AerSimulator:
    return AerSimulator(method="automatic")


def _run_backend(circuit: QuantumCircuit, backend: AerSimulator, shots: Optional[int] = None):
    compiled = transpile(circuit, backend)
    run_kwargs = {"shots": shots} if shots is not None else {}
    return backend.run(compiled, **run_kwargs).result()
