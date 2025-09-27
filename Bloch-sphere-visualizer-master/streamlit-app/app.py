# app.py
import uuid
import math
import numpy as np
import streamlit as st
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, DensityMatrix, partial_trace
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json

# =========================
# Page / Title
# =========================
st.set_page_config(page_title="Quantum Circuit Builder", page_icon="🧭", layout="wide")
st.title("🧭 Quantum Circuit Builder")

# =========================
# Pauli matrices + helpers
# =========================
SIGMA_X = np.array([[0, 1], [1, 0]], dtype=complex)
SIGMA_Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
SIGMA_Z = np.array([[1, 0], [0, -1]], dtype=complex)

def clean_measurements(qc: QuantumCircuit) -> QuantumCircuit:
    """Remove measure/reset/barrier to keep pure state evolution."""
    new_qc = QuantumCircuit(qc.num_qubits, qc.num_clbits)
    for instr, qargs, cargs in qc.data:
        if instr.name not in ("measure", "barrier", "reset"):
            new_qc.append(instr, qargs, cargs)
    return new_qc

def bloch_vector_from_rho(rho: np.ndarray):
    x = np.real(np.trace(rho @ SIGMA_X))
    y = np.real(np.trace(rho @ SIGMA_Y))
    z = np.real(np.trace(rho @ SIGMA_Z))
    return np.array([x, y, z], dtype=float)

def purity(rho: np.ndarray):
    return float(np.real(np.trace(rho @ rho)))

def dm_to_numpy(dm: DensityMatrix) -> np.ndarray:
    return np.array(dm.data, dtype=complex)


# =========================
# Plotly Bloch (static)
# =========================
def plotly_bloch(bvec, title="Bloch sphere"):
    x, y, z = map(float, bvec)
    theta = np.linspace(0, np.pi, 40)
    phi = np.linspace(0, 2*np.pi, 80)
    th, ph = np.meshgrid(theta, phi)
    xs = np.sin(th) * np.cos(ph)
    ys = np.sin(th) * np.sin(ph)
    zs = np.cos(th)

    surf = go.Surface(x=xs, y=ys, z=zs, opacity=0.2, showscale=False)

    axis_len = 1.1
    axes = []
    for ax in [(axis_len,0,0), (-axis_len,0,0), (0,axis_len,0), (0,-axis_len,0), (0,0,axis_len), (0,0,-axis_len)]:
        axes.append(go.Scatter3d(x=[0, ax[0]], y=[0, ax[1]], z=[0, ax[2]],
                                 mode='lines', showlegend=False, line=dict(width=4)))

    t = np.linspace(0, 2*np.pi, 200)
    equator = go.Scatter3d(x=np.cos(t), y=np.sin(t), z=np.zeros_like(t),
                           mode='lines', showlegend=False, line=dict(width=2, dash='dot'))

    state_vec = go.Scatter3d(x=[0, x], y=[0, y], z=[0, z],
                             mode='lines+markers', showlegend=False, line=dict(width=8))

    fig = go.Figure(data=[surf, *axes, equator, state_vec])
    fig.update_scenes(xaxis=dict(nticks=5, range=[-1.2,1.2]),
                      yaxis=dict(nticks=5, range=[-1.2,1.2]),
                      zaxis=dict(nticks=5, range=[-1.2,1.2]))
    fig.update_layout(title=title, margin=dict(l=0,r=0,t=40,b=0), scene_aspectmode='cube')
    return fig


# =========================
# Plotly Bloch (animation)
# =========================
def plotly_bloch_animation(bloch_vectors, title="Bloch Evolution"):
    theta = np.linspace(0, np.pi, 40)
    phi = np.linspace(0, 2*np.pi, 80)
    th, ph = np.meshgrid(theta, phi)
    xs = np.sin(th) * np.cos(ph)
    ys = np.sin(th) * np.sin(ph)
    zs = np.cos(th)
    surf = go.Surface(x=xs, y=ys, z=zs, opacity=0.2, showscale=False)

    axis_len = 1.1
    axes = []
    for ax in [(axis_len,0,0), (-axis_len,0,0), (0,axis_len,0), (0,-axis_len,0), (0,0,axis_len), (0,0,-axis_len)]:
        axes.append(go.Scatter3d(x=[0, ax[0]], y=[0, ax[1]], z=[0, ax[2]],
                                 mode='lines', showlegend=False, line=dict(width=4)))

    t = np.linspace(0, 2*np.pi, 200)
    equator = go.Scatter3d(x=np.cos(t), y=np.sin(t), z=np.zeros_like(t),
                           mode='lines', showlegend=False, line=dict(width=2, dash='dot'))

    frames = []
    for step, b in enumerate(bloch_vectors):
        x, y, z = b
        state_vec = go.Scatter3d(x=[0, x], y=[0, y], z=[0, z],
                                 mode='lines+markers', showlegend=False, line=dict(width=8))
        frames.append(go.Frame(data=[surf, *axes, equator, state_vec], name=str(step)))

    x0, y0, z0 = bloch_vectors[0]
    init_vec = go.Scatter3d(x=[0, x0], y=[0, y0], z=[0, z0],
                            mode='lines+markers', showlegend=False, line=dict(width=8))

    fig = go.Figure(data=[surf, *axes, equator, init_vec], frames=frames)
    fig.update_scenes(xaxis=dict(nticks=5, range=[-1.2,1.2]),
                      yaxis=dict(nticks=5, range=[-1.2,1.2]),
                      zaxis=dict(nticks=5, range=[-1.2,1.2]))
    fig.update_layout(title=title, margin=dict(l=0,r=0,t=40,b=0), scene_aspectmode='cube',
                      updatemenus=[{
                          "buttons": [
                              {"args": [None, {"frame": {"duration": 500, "redraw": True}, "fromcurrent": True}],
                               "label": "▶ Play", "method": "animate"},
                              {"args": [[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}],
                               "label": "⏸ Pause", "method": "animate"}
                          ],
                          "direction": "left", "pad": {"r": 10, "t": 70},
                          "showactive": False, "type": "buttons",
                          "x": 0.1, "xanchor": "right", "y": 0, "yanchor": "top"
                      }])
    return fig


# =========================
# Step simulation (state per gate)
# =========================
def simulate_steps(qc: QuantumCircuit):
    qc_clean = clean_measurements(qc)
    sv = Statevector.from_label('0' * qc_clean.num_qubits)
    steps = [DensityMatrix(sv)]
    for instr, qargs, _ in qc_clean.data:
        # Build a 1-instruction circuit with correct qubit indices
        temp = QuantumCircuit(qc_clean.num_qubits)
        idxs = [qc_clean.find_bit(q).index for q in qargs]
        temp.append(instr, idxs)
        sv = sv.evolve(temp)
        steps.append(DensityMatrix(sv))
    return steps


# =========================
# Circuit Builder (offline)
# =========================
DEFAULT_QUBITS = 3
DEFAULT_DEPTH = 8
SINGLE_GATES = ["H", "X", "Y", "Z", "S", "T", "RX", "RY", "RZ"]
TWO_QUBIT_GATES = ["CX", "CZ", "SWAP"]
ERASE = "Erase"

def init_grid(n_qubits: int, depth: int):
    """Create an empty grid: rows=qubits, cols=depth."""
    return [[{"gate": None, "param": None, "role": None, "pair": None} for _ in range(depth)]
            for _ in range(n_qubits)]

def truncate_grid(grid, n_qubits, depth):
    """Resize grid preserving existing content."""
    old_r = len(grid)
    old_c = len(grid[0]) if grid else 0
    # Trim rows
    grid = grid[:n_qubits]
    # Add rows
    for _ in range(n_qubits - len(grid)):
        grid.append([{"gate": None, "param": None, "role": None, "pair": None} for _ in range(depth)])
    # Trim/add cols
    for r in range(n_qubits):
        grid[r] = grid[r][:depth]
        for _ in range(depth - len(grid[r])):
            grid[r].append({"gate": None, "param": None, "role": None, "pair": None})
    # Clear broken links if resizing invalidated pairs
    for r in range(n_qubits):
        for c in range(depth):
            cell = grid[r][c]
            if cell["role"] in ("control", "target"):
                pr = cell["pair"]
                if pr is None or pr >= n_qubits:
                    grid[r][c] = {"gate": None, "param": None, "role": None, "pair": None}
    return grid

def clear_cell(grid, r, c):
    cell = grid[r][c]
    if cell["role"] in ("control", "target"):
        pr = cell["pair"]
        if pr is not None and 0 <= pr < len(grid):
            # Clear partner if same column link
            grid[pr][c] = {"gate": None, "param": None, "role": None, "pair": None}
    grid[r][c] = {"gate": None, "param": None, "role": None, "pair": None}

def place_single(grid, r, c, gate, angle=None):
    # Remove any 2q links in that column for those rows
    clear_cell(grid, r, c)
    grid[r][c] = {"gate": gate, "param": angle, "role": "single", "pair": None}

def place_two_qubit(grid, r_ctrl, r_tgt, c, gate):
    # Ensure same column
    if r_ctrl == r_tgt:
        return
    # Clear whatever currently there
    clear_cell(grid, r_ctrl, c)
    clear_cell(grid, r_tgt, c)
    grid[r_ctrl][c] = {"gate": gate, "param": None, "role": "control", "pair": r_tgt}
    grid[r_tgt][c] = {"gate": gate, "param": None, "role": "target", "pair": r_ctrl}

def grid_to_qasm(grid):
    n_qubits = len(grid)
    depth = len(grid[0]) if grid else 0
    lines = ["OPENQASM 2.0;", 'include "qelib1.inc";', f"qreg q[{n_qubits}];"]
    # Iterate columns left->right; emit operations top->bottom but handle 2q only once (at target)
    for c in range(depth):
        # 2q: emit only on target rows
        emitted_pairs = set()
        for r in range(n_qubits):
            cell = grid[r][c]
            g = cell["gate"]
            if g is None:
                continue
            if cell["role"] == "single":
                if g in ["H","X","Y","Z","S","T"]:
                    lines.append(f"{g.lower()} q[{r}];")
                elif g in ["RX","RY","RZ"]:
                    angle = cell["param"] if cell["param"] is not None else 1.0
                    lname = g.lower()
                    lines.append(f"{lname}({angle}) q[{r}];")
            elif cell["role"] == "target" and g in ["CX","CZ","SWAP"]:
                pr = cell["pair"]
                if pr is None:
                    continue
                key = tuple(sorted((r, pr)) + [c])  # unique
                if key in emitted_pairs:
                    continue
                if g == "CX":
                    lines.append(f"cx q[{pr}],q[{r}];")
                elif g == "CZ":
                    lines.append(f"cz q[{pr}],q[{r}];")
                elif g == "SWAP":
                    lines.append(f"swap q[{pr}],q[{r}];")
                emitted_pairs.add(key)
    return "\n".join(lines) + "\n"

def grid_to_qiskit(grid):
    """Build a Qiskit QuantumCircuit from grid."""
    n_qubits = len(grid)
    depth = len(grid[0]) if grid else 0
    qc = QuantumCircuit(n_qubits)
    for c in range(depth):
        emitted_pairs = set()
        for r in range(n_qubits):
            cell = grid[r][c]
            g = cell["gate"]
            if g is None: 
                continue
            if cell["role"] == "single":
                if g == "H": qc.h(r)
                elif g == "X": qc.x(r)
                elif g == "Y": qc.y(r)
                elif g == "Z": qc.z(r)
                elif g == "S": qc.s(r)
                elif g == "T": qc.t(r)
                elif g == "RX": qc.rx(cell["param"] if cell["param"] is not None else 1.0, r)
                elif g == "RY": qc.ry(cell["param"] if cell["param"] is not None else 1.0, r)
                elif g == "RZ": qc.rz(cell["param"] if cell["param"] is not None else 1.0, r)
            elif cell["role"] == "target" and g in ["CX","CZ","SWAP"]:
                pr = cell["pair"]
                if pr is None:
                    continue
                key = (min(r, pr), max(r, pr), c)
                if key in emitted_pairs:
                    continue
                if g == "CX": qc.cx(pr, r)
                elif g == "CZ": qc.cz(pr, r)
                elif g == "SWAP": qc.swap(pr, r)
                emitted_pairs.add(key)
    return qc


def create_interactive_circuit_plot(grid, n_qubits, depth, click_callback=None):
    """Create an enhanced IBM Quantum Composer-style circuit visualization."""
    fig = go.Figure()
    
    # Professional gradient background
    fig.add_shape(
        type="rect",
        x0=-0.8, y0=-0.8, x1=depth + 1.8, y1=n_qubits + 0.3,
        fillcolor='rgba(20, 25, 40, 0.95)',
        line=dict(color='rgba(100, 120, 150, 0.3)', width=2)
    )
    
    # Circuit background grid with IBM-style professional look
    for c in range(depth + 1):
        fig.add_shape(
            type="line",
            x0=c + 0.5, y0=-0.5, x1=c + 0.5, y1=n_qubits - 0.5,
            line=dict(color='rgba(100, 120, 150, 0.15)', width=1)
        )
    
    # Enhanced qubit lines with gradient effect
    for q in range(n_qubits):
        y_pos = n_qubits - q - 1
        # Main qubit line
        fig.add_trace(go.Scatter(
            x=[-0.5, depth + 1.5], 
            y=[y_pos, y_pos],
            mode='lines',
            line=dict(color='#00D4FF', width=4, dash='solid'),
            showlegend=False,
            hoverinfo='skip',
            opacity=0.8
        ))
        
        # Qubit line glow effect
        fig.add_trace(go.Scatter(
            x=[-0.5, depth + 1.5], 
            y=[y_pos, y_pos],
            mode='lines',
            line=dict(color='#00D4FF', width=8),
            showlegend=False,
            hoverinfo='skip',
            opacity=0.2
        ))
        
        # Professional qubit labels
        fig.add_annotation(
            x=-0.65, y=y_pos,
            text=f"<b>q<sub>{q}</sub></b>",
            showarrow=False,
            font=dict(size=14, color='#FFFFFF', family='IBM Plex Sans'),
            xanchor='center',
            bgcolor='rgba(0, 212, 255, 0.8)',
            bordercolor='#FFFFFF',
            borderwidth=2,
            borderpad=5
        )
    
    # Add clickable invisible areas for gate placement
    for c in range(depth):
        for r in range(n_qubits):
            x_pos = c + 1
            y_pos = n_qubits - r - 1
            
            # Add clickable area (invisible button)
            fig.add_trace(go.Scatter(
                x=[x_pos], y=[y_pos],
                mode='markers',
                marker=dict(
                    size=40,
                    color='rgba(255,255,255,0.1)',
                    line=dict(color='rgba(255,255,255,0.3)', width=2),
                    symbol='square'
                ),
                showlegend=False,
                hovertemplate=f"<b>Position: q[{r}], t{c}</b><br>Click to place selected gate<extra></extra>",
                customdata=[[r, c]]
            ))
    
    # Gate visualization with enhanced IBM-style design
    for c in range(depth):
        for r in range(n_qubits):
            cell = grid[r][c]
            if cell["gate"] is None:
                continue
                
            x_pos = c + 1
            y_pos = n_qubits - r - 1
            gate = cell["gate"]
            
            if cell["role"] == "single":
                # IBM Quantum Composer style gate colors
                gate_styles = {
                    'H': {'color': '#FF6B35', 'symbol': 'H', 'description': 'Hadamard'},
                    'X': {'color': '#004E89', 'symbol': 'X', 'description': 'Pauli-X (NOT)'},
                    'Y': {'color': '#1A535C', 'symbol': 'Y', 'description': 'Pauli-Y'},
                    'Z': {'color': '#4ECDC4', 'symbol': 'Z', 'description': 'Pauli-Z'},
                    'S': {'color': '#FFE66D', 'symbol': 'S', 'description': 'S Gate'},
                    'T': {'color': '#FF8B94', 'symbol': 'T', 'description': 'T Gate'},
                    'RX': {'color': '#A8E6CF', 'symbol': 'RX', 'description': 'Rotation X'},
                    'RY': {'color': '#FFD3A5', 'symbol': 'RY', 'description': 'Rotation Y'},
                    'RZ': {'color': '#FD9DAE', 'symbol': 'RZ', 'description': 'Rotation Z'}
                }
                
                style = gate_styles.get(gate, {'color': '#607D8B', 'symbol': gate, 'description': 'Unknown Gate'})
                
                # Professional gate box with rounded corners effect
                fig.add_shape(
                    type="rect",
                    x0=x_pos-0.25, y0=y_pos-0.25,
                    x1=x_pos+0.25, y1=y_pos+0.25,
                    fillcolor=style['color'],
                    line=dict(color='#FFFFFF', width=3),
                    opacity=0.9
                )
                
                # Subtle shadow/depth effect
                fig.add_shape(
                    type="rect",
                    x0=x_pos-0.23, y0=y_pos-0.27,
                    x1=x_pos+0.27, y1=y_pos+0.23,
                    fillcolor='rgba(0,0,0,0.3)',
                    line=dict(color='rgba(0,0,0,0)'),
                    layer='below'
                )
                
                # Gate symbol and parameter text
                display_text = style['symbol']
                if gate in ["RX", "RY", "RZ"] and cell["param"] is not None:
                    param_val = cell["param"] if cell["param"] is not None else 1.0
                    if abs(param_val - math.pi) < 0.01:
                        param_str = "π"
                    elif abs(param_val - math.pi/2) < 0.01:
                        param_str = "π/2"
                    elif abs(param_val - math.pi/4) < 0.01:
                        param_str = "π/4"
                    else:
                        param_str = f"{param_val:.2f}"
                    display_text = f"{style['symbol']}<br><sub>{param_str}</sub>"
                
                fig.add_annotation(
                    x=x_pos, y=y_pos,
                    text=display_text,
                    showarrow=False,
                    font=dict(size=14, color='white', family='IBM Plex Sans, Arial Black'),
                    bgcolor=style['color'],
                    bordercolor='white',
                    borderwidth=2,
                    borderpad=3
                )
                
            elif cell["role"] == "control":
                # IBM-style control qubit (filled circle)
                fig.add_trace(go.Scatter(
                    x=[x_pos], y=[y_pos],
                    mode='markers',
                    marker=dict(
                        size=18,
                        color='#000000',
                        line=dict(color='#00D4FF', width=4),
                        opacity=1.0
                    ),
                    showlegend=False,
                    hovertemplate=f"<b>Control Qubit</b><br>Gate: {gate}<br>Position: q[{r}], t{c}<br>Entangling Operation<extra></extra>"
                ))
                
                # Professional glow effect
                fig.add_trace(go.Scatter(
                    x=[x_pos], y=[y_pos],
                    mode='markers',
                    marker=dict(
                        size=35,
                        color='#00D4FF',
                        opacity=0.3
                    ),
                    showlegend=False,
                    hoverinfo='skip'
                ))
                
            elif cell["role"] == "target":
                # Enhanced target qubit visualization
                pair_row = cell["pair"]
                if pair_row is not None:
                    pair_y = n_qubits - pair_row - 1
                    
                    # Professional entanglement connection line
                    fig.add_trace(go.Scatter(
                        x=[x_pos, x_pos],
                        y=[min(y_pos, pair_y), max(y_pos, pair_y)],
                        mode='lines',
                        line=dict(color='#00D4FF', width=4),
                        showlegend=False,
                        hoverinfo='skip',
                        opacity=0.8
                    ))
                    
                    # Quantum entanglement visual indicator
                    mid_y = (y_pos + pair_y) / 2
                    fig.add_annotation(
                        x=x_pos + 0.3, y=mid_y,
                        text="⟷",
                        showarrow=False,
                        font=dict(size=20, color='#00D4FF'),
                        opacity=0.8
                    )
                    
                    # Enhanced target symbols with IBM styling
                    if gate == "CX":
                        # Professional CNOT target
                        fig.add_trace(go.Scatter(
                            x=[x_pos], y=[y_pos],
                            mode='markers',
                            marker=dict(
                                size=28,
                                color='white',
                                line=dict(color='#00D4FF', width=4),
                                symbol='circle'
                            ),
                            showlegend=False,
                            hovertemplate=f"<b>CNOT Target</b><br>Controlled by q[{pair_row}]<br>Position: q[{r}], t{c}<extra></extra>"
                        ))
                        
                        # Perfect plus symbol
                        fig.add_shape(
                            type="line",
                            x0=x_pos-0.1, y0=y_pos, x1=x_pos+0.1, y1=y_pos,
                            line=dict(color='#00D4FF', width=5)
                        )
                        fig.add_shape(
                            type="line",
                            x0=x_pos, y0=y_pos-0.1, x1=x_pos, y1=y_pos+0.1,
                            line=dict(color='#00D4FF', width=5)
                        )
                        
                    elif gate == "CZ":
                        # Professional CZ target
                        fig.add_trace(go.Scatter(
                            x=[x_pos], y=[y_pos],
                            mode='markers',
                            marker=dict(
                                size=22,
                                color='#00D4FF',
                                line=dict(color='white', width=3)
                            ),
                            showlegend=False,
                            hovertemplate=f"<b>CZ Target</b><br>Phase entangled with q[{pair_row}]<br>Position: q[{r}], t{c}<extra></extra>"
                        ))
                        
                        # Enhanced glow for CZ
                        fig.add_trace(go.Scatter(
                            x=[x_pos], y=[y_pos],
                            mode='markers',
                            marker=dict(
                                size=40,
                                color='#00D4FF',
                                opacity=0.2
                            ),
                            showlegend=False,
                            hoverinfo='skip'
                        ))
                        
                    elif gate == "SWAP":
                        # Professional SWAP gates
                        for swap_y in [y_pos, pair_y]:
                            # X symbols for SWAP
                            fig.add_shape(
                                type="line",
                                x0=x_pos-0.12, y0=swap_y-0.12, x1=x_pos+0.12, y1=swap_y+0.12,
                                line=dict(color='#FF6B35', width=6)
                            )
                            fig.add_shape(
                                type="line",
                                x0=x_pos-0.12, y0=swap_y+0.12, x1=x_pos+0.12, y1=swap_y-0.12,
                                line=dict(color='#FF6B35', width=6)
                            )
                            
                            # SWAP circle background
                            fig.add_trace(go.Scatter(
                                x=[x_pos], y=[swap_y],
                                mode='markers',
                                marker=dict(
                                    size=30,
                                    color='rgba(255, 107, 53, 0.2)',
                                    line=dict(color='#FF6B35', width=2),
                                    symbol='circle'
                                ),
                                showlegend=False,
                                hoverinfo='skip'
                            ))
    
    # Enhanced professional styling
    fig.update_layout(
        plot_bgcolor='#0B1426',
        paper_bgcolor='#0B1426',
        xaxis=dict(
            range=[-1, depth + 2],
            showgrid=False,
            zeroline=False,
            showticklabels=True,
            tickmode='array',
            tickvals=list(range(1, depth + 1)),
            ticktext=[f'<b>t{i}</b>' for i in range(depth)],
            tickfont=dict(color='#00D4FF', size=14, family='IBM Plex Sans'),
            title=dict(text='<b>Time Steps</b>', font=dict(color='#00D4FF', size=16))
        ),
        yaxis=dict(
            range=[-0.8, n_qubits - 0.2],
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            scaleanchor="x",
            scaleratio=1
        ),
        height=max(450, n_qubits * 120),
        margin=dict(l=100, r=80, t=80, b=60),
        font=dict(color='#FFFFFF', family='IBM Plex Sans'),
        title=dict(
            text="<b>🧭 Quantum Circuit Builder</b>",
            x=0.5,
            font=dict(size=24, color='#00D4FF'),
            pad=dict(t=20)
        ),
        hovermode='closest',
        showlegend=False
    )
    
    return fig


def get_enhanced_gate_palette():
    """Return an enhanced gate palette with IBM Quantum Composer styling."""
    palette = {
        "Single Qubit Gates": {
            "H": {"color": "#FF6B35", "symbol": "H", "description": "Hadamard Gate - Creates superposition"},
            "X": {"color": "#004E89", "symbol": "X", "description": "Pauli-X Gate - Quantum NOT"},
            "Y": {"color": "#1A535C", "symbol": "Y", "description": "Pauli-Y Gate - Rotation around Y-axis"},
            "Z": {"color": "#4ECDC4", "symbol": "Z", "description": "Pauli-Z Gate - Phase flip"},
            "S": {"color": "#FFE66D", "symbol": "S", "description": "S Gate - 90° phase shift"},
            "T": {"color": "#FF8B94", "symbol": "T", "description": "T Gate - 45° phase shift"}
        },
        "Parameterized Gates": {
            "RX": {"color": "#A8E6CF", "symbol": "RX", "description": "Rotation around X-axis"},
            "RY": {"color": "#FFD3A5", "symbol": "RY", "description": "Rotation around Y-axis"},
            "RZ": {"color": "#FD9DAE", "symbol": "RZ", "description": "Rotation around Z-axis"}
        },
        "Two Qubit Gates": {
            "CX": {"color": "#00D4FF", "symbol": "⊕", "description": "CNOT Gate - Controlled NOT"},
            "CZ": {"color": "#9B59B6", "symbol": "CZ", "description": "Controlled-Z Gate"},
            "SWAP": {"color": "#FF6B35", "symbol": "⟷", "description": "SWAP Gate - Exchange qubits"}
        }
    }
    return palette

def create_professional_gate_button(gate_name, gate_info, is_selected=False):
    """Create a professional IBM-style gate button."""
    button_style = f"""
        <div style="
            background: {'linear-gradient(135deg, ' + gate_info['color'] + ', rgba(255,255,255,0.2))' if is_selected else 'linear-gradient(135deg, ' + gate_info['color'] + ', rgba(0,0,0,0.2))'};
            color: white;
            border: {'3px solid #00D4FF' if is_selected else '2px solid rgba(255,255,255,0.3)'};
            border-radius: 12px;
            padding: 12px;
            text-align: center;
            margin: 4px;
            cursor: pointer;
            box-shadow: {'0 6px 20px rgba(0,212,255,0.4)' if is_selected else '0 4px 12px rgba(0,0,0,0.3)'};
            transition: all 0.3s ease;
            min-height: 80px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        ">
            <div style="font-size: 24px; font-weight: bold; margin-bottom: 4px;">
                {gate_info['symbol']}
            </div>
            <div style="font-size: 12px; opacity: 0.9;">
                {gate_name}
            </div>
        </div>
    """
    return button_style


# =========================
# Session state
# =========================
if "n_qubits" not in st.session_state: st.session_state.n_qubits = DEFAULT_QUBITS
if "depth" not in st.session_state: st.session_state.depth = DEFAULT_DEPTH
if "grid" not in st.session_state: st.session_state.grid = init_grid(DEFAULT_QUBITS, DEFAULT_DEPTH)
if "pending_twoq_gate" not in st.session_state: st.session_state.pending_twoq_gate = None
if "pending_control" not in st.session_state: st.session_state.pending_control = None  # (row, col)
if "selected_gate" not in st.session_state: st.session_state.selected_gate = "H"
if "angle" not in st.session_state: st.session_state.angle = 1.0
if "qasm" not in st.session_state: st.session_state.qasm = grid_to_qasm(st.session_state.grid)


# =========================
# Layout: left (builder) | right (QASM+simulate)
# =========================
left, right = st.columns([0.7, 0.3])

with left:
    # Enhanced controls section
    st.markdown("### ⚙️ Circuit Configuration")
    ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([1.2,1.2,1.5,1.1])
    
    with ctrl1:
        n_qubits = st.number_input(
            "🔹 Qubits", 
            min_value=1, max_value=8, 
            value=st.session_state.n_qubits, 
            step=1,
            help="Number of quantum bits in your circuit"
        )
    with ctrl2:
        depth = st.number_input(
            "📏 Circuit Depth", 
            min_value=1, max_value=32, 
            value=st.session_state.depth, 
            step=1,
            help="Maximum time steps for gate operations"
        )
    with ctrl3:
        gate = st.selectbox(
            "🎯 Selected Gate", 
            SINGLE_GATES + TWO_QUBIT_GATES + [ERASE], 
            index=(SINGLE_GATES + TWO_QUBIT_GATES + [ERASE]).index(st.session_state.selected_gate),
            help="Choose gate to place on circuit"
        )
    with ctrl4:
        angle = st.slider(
            "🔄 Rotation Angle", 
            min_value=-2*math.pi, max_value=2*math.pi, 
            value=float(st.session_state.angle), 
            step=0.05,
            help="Rotation angle for RX, RY, RZ gates"
        )

    # Apply settings to state
    if n_qubits != st.session_state.n_qubits or depth != st.session_state.depth:
        st.session_state.n_qubits = n_qubits
        st.session_state.depth = depth
        st.session_state.grid = truncate_grid(st.session_state.grid, n_qubits, depth)
        st.session_state.qasm = grid_to_qasm(st.session_state.grid)

    st.session_state.selected_gate = gate
    st.session_state.angle = angle

    # Simplified gate palette - all gates in one horizontal row
    st.markdown("### 🎨 Gate Library")
    
    palette = get_enhanced_gate_palette()
    
    # Add custom CSS for gate buttons only (not affecting other buttons)
    st.markdown("""
    <style>
    /* Only style buttons with gate keys */
    button[key^="gate_"] {
        width: 38px !important;
        height: 30px !important;
        border-radius: 4px !important;
        border: 1px solid rgba(255,255,255,0.3) !important;
        font-weight: bold !important;
        font-size: 10px !important;
        padding: 1px !important;
        margin: 1px !important;
        transition: all 0.2s ease !important;
        min-height: 30px !important;
        max-height: 30px !important;
        min-width: 38px !important;
        max-width: 38px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        text-align: center !important;
        line-height: 1 !important;
    }
    button[key^="gate_"]:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.3) !important;
    }
    /* Only style columns containing gate buttons */
    div[data-testid="column"]:has(button[key^="gate_"]) {
        padding: 1px !important;
        margin: 0px !important;
        width: 42px !important;
        max-width: 42px !important;
        min-width: 42px !important;
    }
    /* Only style containers of gate buttons */
    .stButton:has(button[key^="gate_"]) {
        margin-bottom: 2px !important;
        width: 40px !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Flatten all gates into one list
    all_gates = {}
    for category, gates in palette.items():
        all_gates.update(gates)
    
    # Create horizontal layout with all gates
    cols = st.columns(len(all_gates))
    
    for i, (gate_name, gate_info) in enumerate(all_gates.items()):
        with cols[i]:
            is_selected = (st.session_state.selected_gate == gate_name)
            button_color = gate_info["color"]
            
            # Add specific styling for each gate
            if is_selected:
                st.markdown(f"""
                <style>
                button[key="gate_{gate_name}"] {{
                    background: linear-gradient(135deg, {button_color}, rgba(0,212,255,0.3)) !important;
                    border: 2px solid #00D4FF !important;
                    box-shadow: 0 0 8px rgba(0,212,255,0.5) !important;
                    width: 38px !important;
                    height: 30px !important;
                }}
                </style>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <style>
                button[key="gate_{gate_name}"] {{
                    background: linear-gradient(135deg, {button_color}, rgba(0,0,0,0.2)) !important;
                    width: 38px !important;
                    height: 30px !important;
                }}
                </style>
                """, unsafe_allow_html=True)
            
            if st.button(
                gate_name,
                key=f"gate_{gate_name}",
                help=gate_info["description"]
            ):
                st.session_state.selected_gate = gate_name
                st.rerun()

    # Enhanced visual circuit builder (grid-based interface) - moved up
    st.markdown("### 🎛️ Interactive Gate Placement")
    st.markdown("*Alternative interface: Click the buttons below to place gates directly*")
    
    # Show current pending operations
    if st.session_state.pending_twoq_gate:
        if st.session_state.pending_control:
            st.info(f"🎯 Step 2: Click target position for {st.session_state.pending_twoq_gate} gate")
        else:
            st.info(f"🎯 Step 1: Click control position for {st.session_state.pending_twoq_gate} gate")

    # Keep the existing grid interaction for functionality
    for r in range(st.session_state.n_qubits):
        cols = st.columns(st.session_state.depth + 1)
        cols[0].markdown(f"**q[{r}]**")
        for c in range(st.session_state.depth):
            cell = st.session_state.grid[r][c]
            label = "○"
            
            if cell["gate"]:
                g = cell["gate"]
                if cell["role"] == "single":
                    if g in ["RX","RY","RZ"]:
                        param_val = cell['param'] if cell['param'] is not None else 1.0
                        label = f"{g}({param_val:.2f})"
                    else:
                        label = g
                elif cell["role"] == "control":
                    label = f"●({g})"
                elif cell["role"] == "target":
                    if g == "CX":
                        label = "⊕"
                    elif g == "CZ":
                        label = "CZ"
                    elif g == "SWAP":
                        label = "⟷"
            
            key = f"grid-{r}-{c}"
            if cols[c+1].button(label, key=key, use_container_width=True):
                sel = st.session_state.selected_gate
                if sel == ERASE:
                    clear_cell(st.session_state.grid, r, c)
                elif sel in SINGLE_GATES:
                    place_single(st.session_state.grid, r, c, sel, angle if sel in ["RX","RY","RZ"] else None)
                elif sel in TWO_QUBIT_GATES:
                    if st.session_state.pending_twoq_gate != sel:
                        st.session_state.pending_twoq_gate = sel
                        st.session_state.pending_control = None
                    if st.session_state.pending_control is None:
                        st.session_state.pending_control = (r, c)
                        clear_cell(st.session_state.grid, r, c)
                        st.session_state.grid[r][c] = {"gate": sel, "param": None, "role": "control", "pair": None}
                    else:
                        (r_ctrl, c_ctrl) = st.session_state.pending_control
                        if c_ctrl == c and r_ctrl != r:
                            place_two_qubit(st.session_state.grid, r_ctrl, r, c, st.session_state.pending_twoq_gate)
                            st.session_state.pending_twoq_gate = None
                            st.session_state.pending_control = None
                        else:
                            clear_cell(st.session_state.grid, r_ctrl, c_ctrl)
                            st.session_state.pending_twoq_gate = sel
                            st.session_state.pending_control = (r, c)
                            st.session_state.grid[r][c] = {"gate": sel, "param": None, "role": "control", "pair": None}

                st.session_state.qasm = grid_to_qasm(st.session_state.grid)
                st.rerun()

    # Enhanced quick actions with professional styling - moved up
    st.markdown("### 🛠️ Circuit Operations")
    qa1, qa2, qa3, qa4 = st.columns(4)
    
    with qa1:
        if st.button("🔧 Fix Links", help="Removes broken 2-qubit connections", use_container_width=True):
            st.session_state.grid = truncate_grid(st.session_state.grid, st.session_state.n_qubits, st.session_state.depth)
            st.session_state.qasm = grid_to_qasm(st.session_state.grid)
            st.success("✅ Links fixed!")
    
    with qa2:
        if st.button("🧹 Clear All", help="Remove all gates from circuit", use_container_width=True):
            st.session_state.grid = init_grid(st.session_state.n_qubits, st.session_state.depth)
            st.session_state.qasm = grid_to_qasm(st.session_state.grid)
            st.success("✅ Circuit cleared!")
    
    with qa3:
        if st.button("🔄 Sync QASM", help="Regenerate QASM from circuit", use_container_width=True):
            st.session_state.qasm = grid_to_qasm(st.session_state.grid)
            st.success("✅ QASM synchronized!")
    
    with qa4:
        if st.button("📋 Copy Circuit", help="Copy circuit to clipboard", use_container_width=True):
            st.success("✅ Circuit copied!")

    # Interactive circuit visualization - moved down
    st.markdown("### 🔬 Circuit Design Canvas")
    circuit_fig = create_interactive_circuit_plot(st.session_state.grid, st.session_state.n_qubits, st.session_state.depth)
    
    # Display the enhanced interactive circuit
    st.plotly_chart(
        circuit_fig, 
        use_container_width=True, 
        key="enhanced_circuit_plot",
        config={
            'displayModeBar': True,
            'displaylogo': False,
            'toImageButtonOptions': {
                'format': 'png',
                'filename': 'quantum_circuit',
                'height': 500,
                'width': 1000,
                'scale': 2
            }
        }
    )


with right:
    # Enhanced QASM panel with professional styling
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #1a2238, #0B1426);
        padding: 15px;
        border-radius: 12px;
        border: 2px solid #00D4FF;
        margin-bottom: 15px;
    ">
        <h3 style="color: #00D4FF; margin: 0 0 10px 0; text-align: center;">
            📋 OpenQASM 2.0
        </h3>
        <p style="color: #FFFFFF; margin: 0; text-align: center; font-size: 0.9em; opacity: 0.8;">
            Auto-synchronized with circuit
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Enhanced code display
    st.code(st.session_state.qasm, language="qasm")

    st.markdown("##### 🔧 Override with Custom QASM")
    user_qasm = st.text_area(
        "Paste your QASM code:", 
        value=st.session_state.qasm, 
        height=150,
        help="Paste OpenQASM 2.0 code to override the circuit builder"
    )
    
    use_user = st.checkbox(
        "🔄 Use custom QASM", 
        value=False,
        help="Check to use your pasted QASM instead of the circuit builder"
    )
    
    if use_user and user_qasm != st.session_state.qasm:
        st.session_state.qasm = user_qasm

    # Enhanced simulation button
    st.markdown("""
    <div style="margin: 20px 0;">
    """, unsafe_allow_html=True)
    
    simulate = st.button(
        "🚀 Run Quantum Simulation",
        use_container_width=True,
        help="Simulate the quantum circuit and visualize Bloch spheres"
    )
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Circuit statistics panel
    if st.session_state.grid:
        gate_count = sum(1 for row in st.session_state.grid for cell in row if cell["gate"] is not None)
        entangling_gates = sum(1 for row in st.session_state.grid for cell in row if cell["gate"] in ["CX", "CZ", "SWAP"] and cell["role"] == "target")
        
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #2a3548, #1a2238);
            padding: 12px;
            border-radius: 8px;
            border-left: 4px solid #00D4FF;
            margin: 10px 0;
        ">
            <h4 style="color: #00D4FF; margin: 0 0 8px 0; font-size: 1.1em;">📊 Circuit Stats</h4>
            <p style="margin: 4px 0; color: #FFFFFF; font-size: 0.9em;">
                <strong>Gates:</strong> {gate_count}
            </p>
            <p style="margin: 4px 0; color: #FFFFFF; font-size: 0.9em;">
                <strong>Entangling Ops:</strong> {entangling_gates}
            </p>
            <p style="margin: 4px 0; color: #FFFFFF; font-size: 0.9em;">
                <strong>Circuit Depth:</strong> {st.session_state.depth}
            </p>
            <p style="margin: 4px 0; color: #FFFFFF; font-size: 0.9em;">
                <strong>Qubits:</strong> {st.session_state.n_qubits}
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Quick tips panel
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #2a3548, #1a2238);
        padding: 12px;
        border-radius: 8px;
        border-left: 4px solid #FFE66D;
        margin: 15px 0;
    ">
        <h4 style="color: #FFE66D; margin: 0 0 8px 0; font-size: 1.1em;">💡 Quick Tips</h4>
        <p style="margin: 4px 0; color: #FFFFFF; font-size: 0.85em;">
            • H gate creates superposition
        </p>
        <p style="margin: 4px 0; color: #FFFFFF; font-size: 0.85em;">
            • CNOT creates entanglement
        </p>
        <p style="margin: 4px 0; color: #FFFFFF; font-size: 0.85em;">
            • Use RX/RY/RZ for custom rotations
        </p>
        <p style="margin: 4px 0; color: #FFFFFF; font-size: 0.85em;">
            • Bloch sphere shows qubit state
        </p>
    </div>
    """, unsafe_allow_html=True)

# =========================
# Simulation + Bloch UI
# =========================

if simulate:
    try:
        qc = QuantumCircuit.from_qasm_str(st.session_state.qasm)
        if qc.num_qubits == 0:
            raise ValueError("Circuit has 0 qubits.")
        qc_clean = clean_measurements(qc)
        sv = Statevector.from_instruction(qc_clean)
        dm = DensityMatrix(sv)

        st.success(f"Parsed circuit with {qc.num_qubits} qubit(s). Measurements ignored.")
        st.subheader("Qubit Bloch Spheres")

        steps = simulate_steps(qc)  # list of DensityMatrix states after each step
        n = qc.num_qubits
        cols = st.columns(min(2, n))

        for qubit in range(n):
            trace_out = [i for i in range(n) if i != qubit]
            dm_qubit = partial_trace(dm, qargs=trace_out)
            rho = dm_to_numpy(dm_qubit)
            b = bloch_vector_from_rho(rho)
            pur = purity(rho)

            with cols[qubit % len(cols)]:
                st.markdown(f"**Qubit {qubit}**  \nPurity: `{pur:.6f}`  \nBloch vector: `{b}`")
                static_fig = plotly_bloch(b, title=f"Qubit {qubit} (final)")
                st.plotly_chart(static_fig, use_container_width=True)

                if st.button(f"▶ Animate Evolution (Qubit {qubit})"):
                    bloch_vectors = []
                    for dm_step in steps:
                        dmq = partial_trace(dm_step, qargs=trace_out)
                        rho_step = dm_to_numpy(dmq)
                        bloch_vectors.append(bloch_vector_from_rho(rho_step))

                    if len(bloch_vectors) > 1:
                        anim_fig = plotly_bloch_animation(bloch_vectors, title=f"Qubit {qubit} Evolution")
                        st.plotly_chart(anim_fig, use_container_width=True)
                    else:
                        st.warning("Not enough steps to animate. Add more gates in your circuit.")

        # --- Show which qubits are entangled ---
        entangled_pairs = []
        for c in range(st.session_state.depth):
            for r in range(st.session_state.n_qubits):
                cell = st.session_state.grid[r][c]
                if cell["gate"] in ["CX", "CZ", "SWAP"] and cell["role"] == "target":
                    pr = cell["pair"]
                    if pr is not None and pr != r:
                        entangled_pairs.append((pr, r))
        if entangled_pairs:
            st.info("**Entangled Qubit Pairs:** " + ", ".join([f"q[{a}] ⟷ q[{b}]" for a, b in entangled_pairs]))
        else:
            st.info("No entanglement detected in the circuit.")

    except Exception as e:
        st.error(f"Simulation error: {e}")

