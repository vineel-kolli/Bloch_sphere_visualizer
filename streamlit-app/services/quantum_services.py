"""Core quantum logic, simulations, and circuit grid utilities."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import math
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector, partial_trace

# ---------------------------------------------------------------------------
# Constants & defaults
# ---------------------------------------------------------------------------
SIGMA_X = np.array([[0, 1], [1, 0]], dtype=complex)
SIGMA_Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
SIGMA_Z = np.array([[1, 0], [0, -1]], dtype=complex)

CELL_TEMPLATE = {"gate": None, "param": None, "role": None, "pair": None}

DEFAULT_QUBITS = 3
DEFAULT_DEPTH = 8
SINGLE_GATES = ["H", "X", "Y", "Z", "S", "T", "RX", "RY", "RZ"]
TWO_QUBIT_GATES = ["CX", "CZ", "SWAP"]
ERASE = "Erase"


@dataclass
class BlochSnapshot:
    """Captures instantaneous Bloch data for a single qubit."""

    qubit: int
    vector: np.ndarray
    purity: float


@dataclass
class SimulationPayload:
    """Structured response for quantum simulations."""

    circuit: QuantumCircuit
    density_matrix: DensityMatrix
    step_density_matrices: List[DensityMatrix]
    bloch_snapshots: List[BlochSnapshot]


# ---------------------------------------------------------------------------
# Session helpers
# ---------------------------------------------------------------------------
def create_cell() -> Dict[str, Optional[float]]:
    return dict(CELL_TEMPLATE)


def init_grid(n_qubits: int, depth: int) -> List[List[Dict[str, Optional[float]]]]:
    return [[create_cell() for _ in range(depth)] for _ in range(n_qubits)]


def truncate_grid(
    grid: List[List[Dict[str, Optional[float]]]], n_qubits: int, depth: int
) -> List[List[Dict[str, Optional[float]]]]:
    grid = grid[:n_qubits]
    while len(grid) < n_qubits:
        grid.append([create_cell() for _ in range(depth)])

    for row in grid:
        del row[depth:]
        while len(row) < depth:
            row.append(create_cell())

    for r in range(n_qubits):
        for c in range(depth):
            cell = grid[r][c]
            if cell["role"] in {"control", "target"}:
                partner = cell["pair"]
                if partner is None or partner >= n_qubits:
                    grid[r][c] = create_cell()
    return grid


def clear_cell(grid: List[List[Dict[str, Optional[float]]]], r: int, c: int) -> None:
    cell = grid[r][c]
    if cell["role"] in {"control", "target"}:
        partner = cell["pair"]
        if partner is not None and 0 <= partner < len(grid):
            grid[partner][c] = create_cell()
    grid[r][c] = create_cell()


def place_single(
    grid: List[List[Dict[str, Optional[float]]]],
    r: int,
    c: int,
    gate: str,
    angle: Optional[float] = None,
) -> None:
    clear_cell(grid, r, c)
    grid[r][c] = {"gate": gate, "param": angle, "role": "single", "pair": None}


def place_two_qubit(
    grid: List[List[Dict[str, Optional[float]]]],
    r_ctrl: int,
    r_tgt: int,
    c: int,
    gate: str,
) -> None:
    if r_ctrl == r_tgt:
        return
    clear_cell(grid, r_ctrl, c)
    clear_cell(grid, r_tgt, c)
    grid[r_ctrl][c] = {"gate": gate, "param": None, "role": "control", "pair": r_tgt}
    grid[r_tgt][c] = {"gate": gate, "param": None, "role": "target", "pair": r_ctrl}


# ---------------------------------------------------------------------------
# Circuit conversions
# ---------------------------------------------------------------------------
def grid_to_qasm(grid: Sequence[Sequence[Dict[str, Optional[float]]]]) -> str:
    n_qubits = len(grid)
    if n_qubits == 0:
        return ""
    depth = len(grid[0]) if grid else 0
    lines = ["OPENQASM 2.0;", 'include "qelib1.inc";', f"qreg q[{n_qubits}];"]

    for c in range(depth):
        emitted_pairs: set[Tuple[int, int, int]] = set()
        for r in range(n_qubits):
            cell = grid[r][c]
            gate = cell.get("gate")
            if gate is None:
                continue
            role = cell.get("role")
            if role == "single":
                angle = cell.get("param", 1.0)
                if gate in {"H", "X", "Y", "Z", "S", "T"}:
                    lines.append(f"{gate.lower()} q[{r}];")
                elif gate in {"RX", "RY", "RZ"}:
                    lines.append(f"{gate.lower()}({angle}) q[{r}];")
            elif role == "target" and gate in {"CX", "CZ", "SWAP"}:
                partner = cell.get("pair")
                if partner is None:
                    continue
                key = (min(r, partner), max(r, partner), c)
                if key in emitted_pairs:
                    continue
                if gate == "CX":
                    lines.append(f"cx q[{partner}],q[{r}];")
                elif gate == "CZ":
                    lines.append(f"cz q[{partner}],q[{r}];")
                elif gate == "SWAP":
                    lines.append(f"swap q[{partner}],q[{r}];")
                emitted_pairs.add(key)
    return "\n".join(lines) + "\n"


def grid_to_qiskit(grid: Sequence[Sequence[Dict[str, Optional[float]]]]) -> QuantumCircuit:
    n_qubits = len(grid)
    circuit = QuantumCircuit(n_qubits)
    depth = len(grid[0]) if n_qubits else 0
    for c in range(depth):
        emitted_pairs: set[Tuple[int, int, int]] = set()
        for r in range(n_qubits):
            cell = grid[r][c]
            gate = cell.get("gate")
            if gate is None:
                continue
            role = cell.get("role")
            if role == "single":
                angle = cell.get("param", 1.0)
                if gate == "H":
                    circuit.h(r)
                elif gate == "X":
                    circuit.x(r)
                elif gate == "Y":
                    circuit.y(r)
                elif gate == "Z":
                    circuit.z(r)
                elif gate == "S":
                    circuit.s(r)
                elif gate == "T":
                    circuit.t(r)
                elif gate == "RX":
                    circuit.rx(angle, r)
                elif gate == "RY":
                    circuit.ry(angle, r)
                elif gate == "RZ":
                    circuit.rz(angle, r)
            elif role == "target" and gate in {"CX", "CZ", "SWAP"}:
                partner = cell.get("pair")
                if partner is None:
                    continue
                key = (min(r, partner), max(r, partner), c)
                if key in emitted_pairs:
                    continue
                if gate == "CX":
                    circuit.cx(partner, r)
                elif gate == "CZ":
                    circuit.cz(partner, r)
                elif gate == "SWAP":
                    circuit.swap(partner, r)
                emitted_pairs.add(key)
    return circuit


# ---------------------------------------------------------------------------
# Quantum helpers
# ---------------------------------------------------------------------------
def clean_measurements(circuit: QuantumCircuit) -> QuantumCircuit:
    cleaned = QuantumCircuit(circuit.num_qubits, circuit.num_clbits)
    for instr, qargs, cargs in circuit.data:
        if instr.name not in {"measure", "reset", "barrier"}:
            cleaned.append(instr, qargs, cargs)
    return cleaned


def density_matrix_from_circuit(circuit: QuantumCircuit) -> DensityMatrix:
    if circuit.num_qubits == 0:
        raise ValueError("Circuit has no qubits")
    cleaned = clean_measurements(circuit)
    statevector = Statevector.from_instruction(cleaned)
    return DensityMatrix(statevector)


def dm_to_numpy(dm: DensityMatrix) -> np.ndarray:
    return np.array(dm.data, dtype=complex)


def bloch_vector_from_density(rho: np.ndarray) -> np.ndarray:
    x = np.real(np.trace(rho @ SIGMA_X))
    y = np.real(np.trace(rho @ SIGMA_Y))
    z = np.real(np.trace(rho @ SIGMA_Z))
    return np.array([x, y, z], dtype=float)


def state_purity(rho: np.ndarray) -> float:
    return float(np.real(np.trace(rho @ rho)))


def global_mixed_state_bloch_vector(dm: DensityMatrix) -> np.ndarray:
    """
    Compute a global mixed state representation for visualization.
    For multi-qubit systems, this creates a weighted average of the individual 
    qubit Bloch vectors, providing an overall system visualization.
    """
    n_qubits = dm.num_qubits
    if n_qubits == 1:
        # For single qubit, just return the standard Bloch vector
        rho = dm_to_numpy(dm)
        return bloch_vector_from_density(rho)
    
    # For multi-qubit systems, compute weighted average of individual qubit vectors
    vectors = bloch_vectors_for_density(dm)
    purities = []
    
    # Calculate individual qubit purities for weighting
    for qubit in range(n_qubits):
        trace_out = [i for i in range(n_qubits) if i != qubit]
        reduced = partial_trace(dm, qargs=trace_out)
        rho = dm_to_numpy(reduced)
        purities.append(state_purity(rho))
    
    # Compute weighted average (more pure qubits get higher weight)
    total_purity = sum(purities) if sum(purities) > 0 else 1.0
    weights = [p / total_purity for p in purities]
    
    global_vector = np.zeros(3)
    for i, (vector, weight) in enumerate(zip(vectors, weights)):
        global_vector += weight * vector
    
    # Normalize to ensure it stays within the Bloch sphere
    magnitude = np.linalg.norm(global_vector)
    if magnitude > 1.0:
        global_vector = global_vector / magnitude
    
    return global_vector


def simulate_per_gate(circuit: QuantumCircuit) -> List[DensityMatrix]:
    cleaned = clean_measurements(circuit)
    statevector = Statevector.from_label("0" * cleaned.num_qubits)
    steps = [DensityMatrix(statevector)]
    for instr, qargs, _ in cleaned.data:
        temp = QuantumCircuit(cleaned.num_qubits)
        indices = [cleaned.find_bit(q).index for q in qargs]
        temp.append(instr, indices)
        statevector = statevector.evolve(temp)
        steps.append(DensityMatrix(statevector))
    return steps


def bloch_vectors_for_density(dm: DensityMatrix) -> List[np.ndarray]:
    n_qubits = dm.num_qubits
    vectors: List[np.ndarray] = []
    for qubit in range(n_qubits):
        trace_out = [i for i in range(n_qubits) if i != qubit]
        reduced = partial_trace(dm, qargs=trace_out)
        rho = dm_to_numpy(reduced)
        vectors.append(bloch_vector_from_density(rho))
    return vectors


def compute_bloch_snapshots(dm: DensityMatrix) -> List[BlochSnapshot]:
    snapshots: List[BlochSnapshot] = []
    n_qubits = dm.num_qubits
    for qubit in range(n_qubits):
        trace_out = [i for i in range(n_qubits) if i != qubit]
        reduced = partial_trace(dm, qargs=trace_out)
        rho = dm_to_numpy(reduced)
        snapshots.append(
            BlochSnapshot(
                qubit=qubit,
                vector=bloch_vector_from_density(rho),
                purity=state_purity(rho),
            )
        )
    return snapshots


def run_simulation_from_qasm(qasm: str) -> SimulationPayload:
    circuit = QuantumCircuit.from_qasm_str(qasm)
    density = density_matrix_from_circuit(circuit)
    steps = simulate_per_gate(circuit)
    snapshots = compute_bloch_snapshots(density)
    return SimulationPayload(
        circuit=circuit,
        density_matrix=density,
        step_density_matrices=steps,
        bloch_snapshots=snapshots,
    )


def extract_entangled_pairs(grid: Sequence[Sequence[Dict[str, Optional[float]]]]) -> List[Tuple[int, int]]:
    pairs: set[Tuple[int, int]] = set()
    depth = len(grid[0]) if grid else 0
    for c in range(depth):
        for r, row in enumerate(grid):
            cell = row[c]
            if cell.get("gate") in {"CX", "CZ", "SWAP"} and cell.get("role") == "target":
                partner = cell.get("pair")
                if partner is None or partner == r:
                    continue
                pair = tuple(sorted((partner, r)))
                pairs.add(pair)
    return sorted(pairs)


def summarise_circuit(grid: Sequence[Sequence[Dict[str, Optional[float]]]]) -> Dict[str, int]:
    gate_count = 0
    entangling = 0
    for row in grid:
        for cell in row:
            gate = cell.get("gate")
            if gate is None:
                continue
            gate_count += 1
            if gate in {"CX", "CZ", "SWAP"} and cell.get("role") == "target":
                entangling += 1
    return {
        "total_gates": gate_count,
        "entangling_gates": entangling,
        "qubits": len(grid),
        "depth": len(grid[0]) if grid else 0,
    }


@lru_cache(maxsize=16)
def gate_palette() -> Dict[str, Dict[str, Dict[str, str]]]:
    return {
        "Single Qubit Gates": {
            "H": {"color": "#FF6B35", "symbol": "H", "description": "Hadamard"},
            "X": {"color": "#004E89", "symbol": "X", "description": "Pauli-X"},
            "Y": {"color": "#1A535C", "symbol": "Y", "description": "Pauli-Y"},
            "Z": {"color": "#4ECDC4", "symbol": "Z", "description": "Pauli-Z"},
            "S": {"color": "#FFE66D", "symbol": "S", "description": "Phase gate"},
            "T": {"color": "#FF8B94", "symbol": "T", "description": "T gate"},
        },
        "Parameterized Gates": {
            "RX": {"color": "#A8E6CF", "symbol": "RX", "description": "Rotate X"},
            "RY": {"color": "#FFD3A5", "symbol": "RY", "description": "Rotate Y"},
            "RZ": {"color": "#FD9DAE", "symbol": "RZ", "description": "Rotate Z"},
        },
        "Two Qubit Gates": {
            "CX": {"color": "#00D4FF", "symbol": "⊕", "description": "CNOT"},
            "CZ": {"color": "#9B59B6", "symbol": "CZ", "description": "Controlled-Z"},
            "SWAP": {"color": "#FF6B35", "symbol": "⟷", "description": "Swap qubits"},
        },
    }
