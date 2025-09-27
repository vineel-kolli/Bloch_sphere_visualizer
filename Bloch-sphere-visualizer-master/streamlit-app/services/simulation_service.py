"""Simulation utilities bridging the circuit grid and Qiskit backends."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from qiskit import ClassicalRegister, QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector

try:  # Qiskit Aer is optional; fall back to BasicAer if missing
    from qiskit.providers.aer import AerSimulator
except ImportError:  # pragma: no cover - optional dependency
    AerSimulator = None  # type: ignore

try:
    from qiskit.providers.basicaer import QasmSimulatorPy
except ImportError:  # pragma: no cover - optional dependency
    QasmSimulatorPy = None  # type: ignore

from .quantum_services import (
    bloch_vectors_for_density,
    clean_measurements,
    compute_bloch_snapshots,
    density_matrix_from_circuit,
    extract_entangled_pairs,
    grid_to_qasm,
    grid_to_qiskit,
    simulate_per_gate,
)


@dataclass
class BlochSnapshotDTO:
    qubit: int
    vector: List[float]
    purity: float


@dataclass
class SimulationResult:
    circuit: QuantumCircuit
    qasm: str
    probabilities: Dict[str, float]
    counts: Optional[Dict[str, int]]
    bloch_snapshots: List[BlochSnapshotDTO]
    bloch_paths: Dict[int, List[List[float]]]
    entangled_pairs: List[Tuple[int, int]]
    simulator: str


def _statevector_probabilities(circuit: QuantumCircuit) -> Dict[str, float]:
    cleaned = clean_measurements(circuit)
    state = Statevector.from_instruction(cleaned)
    amplitudes = state.probabilities_dict(decimals=12)
    ordering = sorted(amplitudes.keys())
    return {label: float(amplitudes[label]) for label in ordering}


def _counts_to_probabilities(counts: Dict[str, int]) -> Dict[str, float]:
    if not counts:
        return {}
    total = sum(counts.values())
    ordered_keys = sorted(counts.keys())
    return {key: counts[key] / total for key in ordered_keys}


def _bloch_paths_from_density_matrices(
    density_matrices: Sequence[DensityMatrix],
) -> Dict[int, List[List[float]]]:
    per_qubit: Dict[int, List[List[float]]] = {}
    for dm in density_matrices:
        vectors = [vec.tolist() for vec in bloch_vectors_for_density(dm)]
        for qubit, vec in enumerate(vectors):
            per_qubit.setdefault(qubit, []).append(vec)
    return per_qubit


def _instruction_from_entry(entry):
    operation = getattr(entry, "operation", None)
    if operation is not None:
        return operation
    if isinstance(entry, tuple):
        return entry[0]
    return entry


def _has_measurements(circuit: QuantumCircuit) -> bool:
    for entry in circuit.data:
        instr = _instruction_from_entry(entry)
        if getattr(instr, "name", "") == "measure":
            return True
    return False


def _prepare_for_counts(circuit: QuantumCircuit) -> QuantumCircuit:
    if _has_measurements(circuit):
        return circuit

    measured = circuit.copy()
    if measured.num_clbits < measured.num_qubits:
        deficit = measured.num_qubits - measured.num_clbits
        measured.add_register(ClassicalRegister(deficit))

    measured.measure_all(inplace=True)
    return measured


def _run_qasm_counts(circuit: QuantumCircuit, shots: int) -> Dict[str, int]:
    backend = None
    if AerSimulator is not None:
        backend = AerSimulator()
    elif QasmSimulatorPy is not None:
        backend = QasmSimulatorPy()

    if backend is None:
        raise RuntimeError(
            "No QASM-capable backend available. Install qiskit-aer or enable BasicAer."
        )

    job = backend.run(circuit, shots=shots)
    result = job.result()
    try:
        counts = result.get_counts()
    except Exception:  # pragma: no cover - backend-specific signatures
        counts = result.get_counts(circuit)
    return dict(counts)


def simulate_grid(
    grid: Sequence[Sequence[Dict[str, Any]]],
    simulator: str = "statevector",
    custom_qasm: Optional[str] = None,
    shots: int = 1024,
) -> SimulationResult:
    """Run a simulation for the supplied circuit grid."""

    if custom_qasm:
        circuit = QuantumCircuit.from_qasm_str(custom_qasm)
        qasm = custom_qasm
    else:
        circuit = grid_to_qiskit(grid)
        qasm = grid_to_qasm(grid)

    if circuit.num_qubits == 0:
        raise ValueError("Circuit is empty. Add gates before simulating.")

    statevector_probs = _statevector_probabilities(circuit)
    cleaned = clean_measurements(circuit)
    density = density_matrix_from_circuit(circuit)
    bloch_snapshots = [
        BlochSnapshotDTO(qubit=s.qubit, vector=s.vector.tolist(), purity=s.purity)
        for s in compute_bloch_snapshots(density)
    ]
    per_gate_densities = simulate_per_gate(circuit)
    paths = _bloch_paths_from_density_matrices(per_gate_densities)

    counts = None
    probabilities = statevector_probs

    simulator = simulator.lower()
    if simulator == "qasm":
        measured_circuit = _prepare_for_counts(cleaned)
        counts = _run_qasm_counts(measured_circuit, shots)
        probabilities = _counts_to_probabilities(counts)

    entangled = extract_entangled_pairs(grid)

    return SimulationResult(
        circuit=circuit,
        qasm=qasm,
        probabilities=probabilities,
        counts=counts,
        bloch_snapshots=bloch_snapshots,
        bloch_paths=paths,
        entangled_pairs=entangled,
        simulator="qasm" if simulator == "qasm" else "statevector",
    )
