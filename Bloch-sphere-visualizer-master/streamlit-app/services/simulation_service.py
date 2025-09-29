"""Simulation utilities bridging the circuit grid and Qiskit backends."""
from __future__ import annotations

import numbers
import numpy as np
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from qiskit import ClassicalRegister, QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector

try:  # Qiskit Aer is optional; fall back to BasicAer if missing
    from qiskit.providers.aer import AerSimulator
except ImportError:  # pragma: no cover - optional dependency
    AerSimulator = None  # type: ignore

try:  # BasicAer ships with qiskit-terra but guard for minimal installs
    from qiskit import BasicAer
except ImportError:  # pragma: no cover - optional dependency
    BasicAer = None  # type: ignore

try:
    from qiskit.providers.basicaer import QasmSimulatorPy
except ImportError:  # pragma: no cover - optional dependency
    QasmSimulatorPy = None  # type: ignore

from .quantum_services import (
    SINGLE_GATES,
    TWO_QUBIT_GATES,
    bloch_vectors_for_density,
    clean_measurements,
    compute_bloch_snapshots,
    density_matrix_from_circuit,
    extract_entangled_pairs,
    global_mixed_state_bloch_vector,
    grid_to_qasm,
    grid_to_qiskit,
    simulate_per_gate,
    state_purity,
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
    global_mixed_state: List[float]  # New field for global mixed state
    global_mixed_purity: float       # Purity of the global mixed state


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


def _basic_aer_backend():
    if BasicAer is not None:
        try:  # Preferred accessor
            return BasicAer.get_backend("qasm_simulator")
        except Exception:  # pragma: no cover - backend access inconsistencies
            try:
                return BasicAer.QasmSimulator()
            except Exception:  # pragma: no cover - fallback path
                pass

    if QasmSimulatorPy is not None:
        try:
            return QasmSimulatorPy()
        except Exception:  # pragma: no cover - instantiation guard
            return None

    return None


def _validate_grid(grid: Sequence[Sequence[Dict[str, Any]]]) -> Tuple[int, int]:
    if not isinstance(grid, Sequence):
        raise ValueError("Circuit grid is malformed.")

    if len(grid) == 0:
        raise ValueError("Circuit grid has no qubits configured.")

    depths = set()
    for row in grid:
        if not isinstance(row, Sequence):
            raise ValueError("Circuit grid row is malformed.")
        depths.add(len(row))
    if len(depths) > 1:
        raise ValueError("Circuit rows must share the same timeline length.")

    depth = depths.pop() if depths else 0
    n_qubits = len(grid)

    allowed_single = set(SINGLE_GATES)
    allowed_multi = set(TWO_QUBIT_GATES)

    for r, row in enumerate(grid):
        if len(row) != depth:
            raise ValueError("Circuit rows must share the same timeline length.")
        for c, cell in enumerate(row):
            if not isinstance(cell, dict):
                raise ValueError(f"Cell q[{r}] • t{c} is not a mapping.")
            gate = cell.get("gate")
            if gate is None:
                continue
            role = cell.get("role")
            if role == "single":
                if gate not in allowed_single:
                    raise ValueError(
                        f"Unsupported single-qubit gate '{gate}' at q[{r}], t{c}."
                    )
                if gate in {"RX", "RY", "RZ"}:
                    param = cell.get("param")
                    if param is not None and not isinstance(param, numbers.Real):
                        raise ValueError(
                            f"Rotation gate at q[{r}], t{c} requires a numeric angle."
                        )
            elif role in {"control", "target"}:
                if gate not in allowed_multi:
                    raise ValueError(
                        f"Unsupported multi-qubit gate '{gate}' at q[{r}], t{c}."
                    )
                pair = cell.get("pair")
                if not isinstance(pair, int) or not (0 <= pair < n_qubits):
                    raise ValueError("Two-qubit gate references an invalid partner index.")
                if pair == r:
                    raise ValueError("Two-qubit gate cannot target the same qubit.")
            else:
                raise ValueError("Circuit cell is missing role metadata for gate placement.")

    return n_qubits, depth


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
        try:
            backend = AerSimulator()
        except Exception:  # pragma: no cover - Aer misconfiguration
            backend = None

    if backend is None:
        backend = _basic_aer_backend()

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

    try:
        shots = max(1, int(shots))
    except (TypeError, ValueError) as exc:
        raise ValueError("Shots must be a positive integer.") from exc

    try:
        _validate_grid(grid)
    except ValueError as exc:
        raise ValueError(f"Invalid circuit grid: {exc}") from exc

    if custom_qasm:
        try:
            circuit = QuantumCircuit.from_qasm_str(custom_qasm)
        except Exception as exc:  # pragma: no cover - qiskit parsing exceptions
            raise ValueError(f"Failed to parse custom QASM: {exc}") from exc
        qasm = custom_qasm
    else:
        try:
            circuit = grid_to_qiskit(grid)
            qasm = grid_to_qasm(grid)
        except Exception as exc:  # pragma: no cover - conversion safety net
            raise ValueError(f"Unable to build circuit from grid: {exc}") from exc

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
        try:
            counts = _run_qasm_counts(measured_circuit, shots)
        except Exception as exc:  # pragma: no cover - backend exec errors
            raise RuntimeError(f"QASM simulation failed: {exc}") from exc
        probabilities = _counts_to_probabilities(counts)

    entangled = extract_entangled_pairs(grid)

    # Compute global mixed state
    global_vector = global_mixed_state_bloch_vector(density)
    # Compute global purity (trace of density matrix squared)
    rho_global = density.data if hasattr(density, 'data') else density._data
    global_purity = float(np.real(np.trace(rho_global @ rho_global)))

    return SimulationResult(
        circuit=circuit,
        qasm=qasm,
        probabilities=probabilities,
        counts=counts,
        bloch_snapshots=bloch_snapshots,
        bloch_paths=paths,
        entangled_pairs=entangled,
        simulator="qasm" if simulator == "qasm" else "statevector",
        global_mixed_state=global_vector.tolist(),
        global_mixed_purity=global_purity,
    )
