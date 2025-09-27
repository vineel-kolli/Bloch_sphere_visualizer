"""Plotting helpers for the quantum experience."""
from __future__ import annotations

from typing import Iterable, List, Sequence

import numpy as np
import plotly.graph_objects as go
from streamlit_echarts import st_echarts



def bloch_sphere(vector: Sequence[float], title: str = "Bloch sphere") -> go.Figure:
    x, y, z = map(float, vector)
    theta = np.linspace(0, np.pi, 40)
    phi = np.linspace(0, 2 * np.pi, 80)
    th, ph = np.meshgrid(theta, phi)
    xs = np.sin(th) * np.cos(ph)
    ys = np.sin(th) * np.sin(ph)
    zs = np.cos(th)

    surf = go.Surface(x=xs, y=ys, z=zs, opacity=0.2, showscale=False)

    axis_len = 1.1
    axes = []
    for ax in [
        (axis_len, 0, 0),
        (-axis_len, 0, 0),
        (0, axis_len, 0),
        (0, -axis_len, 0),
        (0, 0, axis_len),
        (0, 0, -axis_len),
    ]:
        axes.append(
            go.Scatter3d(
                x=[0, ax[0]],
                y=[0, ax[1]],
                z=[0, ax[2]],
                mode="lines",
                showlegend=False,
                line=dict(width=4),
            )
        )

    t = np.linspace(0, 2 * np.pi, 200)
    equator = go.Scatter3d(
        x=np.cos(t),
        y=np.sin(t),
        z=np.zeros_like(t),
        mode="lines",
        showlegend=False,
        line=dict(width=2, dash="dot"),
    )

    state_vec = go.Scatter3d(
        x=[0, x],
        y=[0, y],
        z=[0, z],
        mode="lines+markers",
        showlegend=False,
        line=dict(width=8),
    )

    fig = go.Figure(data=[surf, *axes, equator, state_vec])
    fig.update_scenes(
        xaxis=dict(nticks=5, range=[-1.2, 1.2]),
        yaxis=dict(nticks=5, range=[-1.2, 1.2]),
        zaxis=dict(nticks=5, range=[-1.2, 1.2]),
    )
    fig.update_layout(
        title=title,
        margin=dict(l=0, r=0, t=40, b=0),
        scene_aspectmode="cube",
        template="plotly_dark",
    )
    return fig


def bloch_evolution_animation(
    bloch_vectors: Sequence[Sequence[float]],
    title: str = "Bloch Evolution",
) -> go.Figure:
    theta = np.linspace(0, np.pi, 40)
    phi = np.linspace(0, 2 * np.pi, 80)
    th, ph = np.meshgrid(theta, phi)
    xs = np.sin(th) * np.cos(ph)
    ys = np.sin(th) * np.sin(ph)
    zs = np.cos(th)
    surf = go.Surface(x=xs, y=ys, z=zs, opacity=0.2, showscale=False)

    axis_len = 1.1
    axes = []
    for ax in [
        (axis_len, 0, 0),
        (-axis_len, 0, 0),
        (0, axis_len, 0),
        (0, -axis_len, 0),
        (0, 0, axis_len),
        (0, 0, -axis_len),
    ]:
        axes.append(
            go.Scatter3d(
                x=[0, ax[0]],
                y=[0, ax[1]],
                z=[0, ax[2]],
                mode="lines",
                showlegend=False,
                line=dict(width=4),
            )
        )

    t = np.linspace(0, 2 * np.pi, 200)
    equator = go.Scatter3d(
        x=np.cos(t),
        y=np.sin(t),
        z=np.zeros_like(t),
        mode="lines",
        showlegend=False,
        line=dict(width=2, dash="dot"),
    )

    frames = []
    for step, b in enumerate(bloch_vectors):
        x, y, z = b
        state_vec = go.Scatter3d(
            x=[0, x],
            y=[0, y],
            z=[0, z],
            mode="lines+markers",
            showlegend=False,
            line=dict(width=8),
        )
        frames.append(go.Frame(data=[surf, *axes, equator, state_vec], name=str(step)))

    x0, y0, z0 = bloch_vectors[0]
    init_vec = go.Scatter3d(
        x=[0, x0],
        y=[0, y0],
        z=[0, z0],
        mode="lines+markers",
        showlegend=False,
        line=dict(width=8),
    )

    fig = go.Figure(data=[surf, *axes, equator, init_vec], frames=frames)
    fig.update_scenes(
        xaxis=dict(nticks=5, range=[-1.2, 1.2]),
        yaxis=dict(nticks=5, range=[-1.2, 1.2]),
        zaxis=dict(nticks=5, range=[-1.2, 1.2]),
    )
    fig.update_layout(
        title=title,
        margin=dict(l=0, r=0, t=40, b=0),
        scene_aspectmode="cube",
        updatemenus=[
            {
                "buttons": [
                    {
                        "args": [
                            None,
                            {
                                "frame": {"duration": 400, "redraw": True},
                                "fromcurrent": True,
                            },
                        ],
                        "label": "▶ Play",
                        "method": "animate",
                    },
                    {
                        "args": [
                            [None],
                            {
                                "frame": {"duration": 0, "redraw": False},
                                "mode": "immediate",
                            },
                        ],
                        "label": "⏸ Pause",
                        "method": "animate",
                    },
                ],
                "direction": "left",
                "pad": {"r": 10, "t": 70},
                "showactive": False,
                "type": "buttons",
                "x": 0.1,
                "xanchor": "right",
                "y": 0,
                "yanchor": "top",
            }
        ],
        template="plotly_dark",
    )
    return fig


def render_probability_echarts(
    labels: Sequence[str],
    probabilities: Sequence[float],
    *,
    key: str,
) -> None:
    options = {
        "backgroundColor": "rgba(8, 15, 32, 0.6)",
        "textStyle": {"color": "#E0F7FA", "fontFamily": "'Orbitron', sans-serif"},
        "grid": {"left": "3%", "right": "3%", "bottom": "8%", "containLabel": True},
        "tooltip": {"trigger": "axis", "backgroundColor": "rgba(0, 212, 255, 0.15)"},
        "xAxis": {
            "type": "category",
            "data": list(labels),
            "axisLabel": {"rotate": 35},
            "axisLine": {"lineStyle": {"color": "#00D4FF"}},
        },
        "yAxis": {
            "type": "value",
            "axisLine": {"lineStyle": {"color": "#00D4FF"}},
            "splitLine": {"lineStyle": {"color": "rgba(0, 212, 255, 0.1)"}},
        },
        "series": [
            {
                "data": list(probabilities),
                "type": "bar",
                "showBackground": True,
                "backgroundStyle": {"color": "rgba(0, 212, 255, 0.08)"},
                "itemStyle": {
                    "borderRadius": [6, 6, 0, 0],
                    "color": {
                        "type": "linear",
                        "x": 0,
                        "y": 0,
                        "x2": 0,
                        "y2": 1,
                        "colorStops": [
                            {"offset": 0, "color": "#00F5FF"},
                            {"offset": 1, "color": "#0072FF"},
                        ],
                    },
                },
            }
        ],
    }
    st_echarts(options=options, height="320px", key=key)


def quantum_circuit_canvas(
    grid,
    n_qubits: int,
    depth: int,
) -> go.Figure:
    """Render an IBM-inspired neon circuit canvas for the designer."""

    fig = go.Figure()

    fig.add_shape(
        type="rect",
        x0=-0.8,
        y0=-0.8,
        x1=depth + 1.8,
        y1=n_qubits + 0.3,
        fillcolor="rgba(12, 18, 35, 0.95)",
        line=dict(color="rgba(0, 212, 255, 0.25)", width=2),
    )

    for c in range(depth + 1):
        fig.add_shape(
            type="line",
            x0=c + 0.5,
            y0=-0.5,
            x1=c + 0.5,
            y1=n_qubits - 0.5,
            line=dict(color="rgba(0, 212, 255, 0.08)", width=1),
        )

    for q in range(n_qubits):
        y_pos = n_qubits - q - 1
        fig.add_trace(
            go.Scatter(
                x=[-0.5, depth + 1.5],
                y=[y_pos, y_pos],
                mode="lines",
                line=dict(color="#00D4FF", width=4),
                showlegend=False,
                hoverinfo="skip",
                opacity=0.85,
            )
        )
        fig.add_annotation(
            x=-0.65,
            y=y_pos,
            text=f"<b>q<sub>{q}</sub></b>",
            showarrow=False,
            font=dict(size=14, color="#FFFFFF", family="Orbitron"),
            xanchor="center",
            bgcolor="rgba(0, 212, 255, 0.6)",
            bordercolor="#FFFFFF",
            borderwidth=1.5,
            borderpad=4,
        )

    for c in range(depth):
        for r in range(n_qubits):
            x_pos = c + 1
            y_pos = n_qubits - r - 1
            fig.add_trace(
                go.Scatter(
                    x=[x_pos],
                    y=[y_pos],
                    mode="markers",
                    marker=dict(
                        size=38,
                        color="rgba(255,255,255,0.05)",
                        line=dict(color="rgba(0, 212, 255, 0.35)", width=2),
                        symbol="square",
                    ),
                    showlegend=False,
                    hovertemplate=f"q[{r}], t{c}<extra></extra>",
                )
            )

    for c in range(depth):
        for r in range(n_qubits):
            cell = grid[r][c]
            gate = cell.get("gate")
            if gate is None:
                continue

            x_pos = c + 1
            y_pos = n_qubits - r - 1
            role = cell.get("role")

            if role == "single":
                palette = {
                    "H": {"color": "#FF6B35", "label": "H"},
                    "X": {"color": "#004E89", "label": "X"},
                    "Y": {"color": "#1A535C", "label": "Y"},
                    "Z": {"color": "#4ECDC4", "label": "Z"},
                    "S": {"color": "#FFE66D", "label": "S"},
                    "T": {"color": "#FF8B94", "label": "T"},
                    "RX": {"color": "#A8E6CF", "label": "RX"},
                    "RY": {"color": "#FFD3A5", "label": "RY"},
                    "RZ": {"color": "#FD9DAE", "label": "RZ"},
                }
                style = palette.get(gate, {"color": "#607D8B", "label": gate})
                fig.add_shape(
                    type="rect",
                    x0=x_pos - 0.25,
                    y0=y_pos - 0.25,
                    x1=x_pos + 0.25,
                    y1=y_pos + 0.25,
                    fillcolor=style["color"],
                    line=dict(color="#FFFFFF", width=2.5),
                    opacity=0.92,
                )
                display = style["label"]
                if gate in {"RX", "RY", "RZ"} and cell.get("param") is not None:
                    angle = cell.get("param")
                    display = f"{style['label']}<br><sub>{angle:.2f}</sub>"
                fig.add_annotation(
                    x=x_pos,
                    y=y_pos,
                    text=display,
                    showarrow=False,
                    font=dict(size=13, color="#FFFFFF", family="Orbitron"),
                )

            elif role == "control":
                fig.add_trace(
                    go.Scatter(
                        x=[x_pos],
                        y=[y_pos],
                        mode="markers",
                        marker=dict(size=16, color="#07111f", line=dict(color="#00D4FF", width=4)),
                        showlegend=False,
                    )
                )
            elif role == "target":
                partner = cell.get("pair")
                if partner is None:
                    continue
                partner_y = n_qubits - partner - 1
                fig.add_trace(
                    go.Scatter(
                        x=[x_pos, x_pos],
                        y=[y_pos, partner_y],
                        mode="lines",
                        line=dict(color="#00D4FF", width=4),
                        showlegend=False,
                    )
                )
                if gate == "CX":
                    fig.add_trace(
                        go.Scatter(
                            x=[x_pos],
                            y=[y_pos],
                            mode="markers",
                            marker=dict(size=24, color="#08122b", line=dict(color="#00D4FF", width=4)),
                            showlegend=False,
                        )
                    )
                    fig.add_shape(
                        type="line",
                        x0=x_pos - 0.09,
                        y0=y_pos,
                        x1=x_pos + 0.09,
                        y1=y_pos,
                        line=dict(color="#00D4FF", width=4),
                    )
                    fig.add_shape(
                        type="line",
                        x0=x_pos,
                        y0=y_pos - 0.09,
                        x1=x_pos,
                        y1=y_pos + 0.09,
                        line=dict(color="#00D4FF", width=4),
                    )
                elif gate == "CZ":
                    fig.add_trace(
                        go.Scatter(
                            x=[x_pos],
                            y=[y_pos],
                            mode="markers",
                            marker=dict(size=22, color="#9B59B6", line=dict(color="#FFFFFF", width=3)),
                            showlegend=False,
                        )
                    )
                elif gate == "SWAP":
                    for swap_y in [y_pos, partner_y]:
                        fig.add_shape(
                            type="line",
                            x0=x_pos - 0.12,
                            y0=swap_y - 0.12,
                            x1=x_pos + 0.12,
                            y1=swap_y + 0.12,
                            line=dict(color="#FF6B35", width=5),
                        )
                        fig.add_shape(
                            type="line",
                            x0=x_pos - 0.12,
                            y0=swap_y + 0.12,
                            x1=x_pos + 0.12,
                            y1=swap_y - 0.12,
                            line=dict(color="#FF6B35", width=5),
                        )

    fig.update_layout(
        plot_bgcolor="#050b1a",
        paper_bgcolor="rgba(5, 11, 26, 0)",
        xaxis=dict(
            range=[-1, depth + 2],
            showgrid=False,
            zeroline=False,
            tickmode="array",
            tickvals=list(range(1, depth + 1)),
            ticktext=[f"<b>t{i}</b>" for i in range(depth)],
            tickfont=dict(color="#00D4FF", size=13, family="Orbitron"),
            title=dict(text="<b>Timeline</b>", font=dict(color="#00D4FF", size=16)),
        ),
        yaxis=dict(
            range=[-0.8, n_qubits - 0.2],
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            scaleanchor="x",
            scaleratio=1,
        ),
        height=max(480, n_qubits * 130),
        margin=dict(l=80, r=60, t=60, b=60),
        font=dict(color="#FFFFFF", family="Orbitron"),
        hovermode="closest",
        showlegend=False,
    )
    return fig
