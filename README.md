# Quantum Bloch Sphere Visualizer

An interactive quantum circuit builder and Bloch sphere visualizer, combining a React landing page with a Streamlit + Qiskit quantum application.

## Project Structure

```text
.
├── landing-page/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── package-lock.json
│
├── streamlit-app/
│   ├── app.py
│   ├── ibm_quantum_composer.py
│   ├── requirements.txt
│   ├── services/
│   ├── ui/
│   └── utils/
│
├── .gitignore
└── README.md
```

## Applications

### 1. React Landing Page

The landing page introduces the Quantum Bloch Sphere Visualizer and provides access to the interactive quantum workspace.

**Technologies:**
- React 18
- Tailwind CSS
- Framer Motion
- Three.js

**Run locally:**

```bash
cd landing-page
npm install
npm start
```

Open:

http://localhost:3000

**Production build:**

```bash
npm run build
```

### 2. Streamlit Quantum Application

The interactive quantum workspace provides circuit construction, simulation, and Bloch sphere visualization.

**Technologies:**
- Python 3.12
- Streamlit
- Qiskit
- Qiskit Aer
- NumPy
- Plotly

**Run locally from the repository root:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate

python -m pip install -r streamlit-app/requirements.txt

python -m streamlit run streamlit-app/app.py
```

Open:

http://localhost:8501

## Features

- Interactive quantum circuit builder.
- Single-qubit and two-qubit quantum gates.
- OpenQASM synchronization.
- Quantum circuit simulation using Qiskit.
- Statevector and measurement-based simulation.
- Bloch sphere visualization.
- Simulation analytics and circuit inspection.

## Deployment

The project uses two separate hosting platforms.

### Streamlit Community Cloud

Deploy the quantum application using:

| Setting | Value |
|---|---|
| Repository | `vineel-kolli/Bloch_sphere_visualizer` |
| Branch | `main` |
| Main file path | `streamlit-app/app.py` |
| Python dependencies | `streamlit-app/requirements.txt` |
| Python version | `3.12` |

Streamlit Community Cloud will provide a public URL for the application.

### Vercel

Deploy the React landing page using:

| Setting | Value |
|---|---|
| Framework | Create React App |
| Root directory | `landing-page` |
| Build command | `npm run build` |
| Output directory | `build` |

Configure this environment variable in Vercel:

```text
REACT_APP_STREAMLIT_URL=https://your-streamlit-app-url
```

Replace the example URL with the actual deployed Streamlit application URL.

The landing page's Start Building buttons open the Streamlit application in a new browser tab.

After changing environment variables, redeploy the Vercel application.

## Development

**Install frontend dependencies:**

```bash
cd landing-page
npm ci
```

**Check Python dependencies:**

```bash
cd ~/projects/bloch-sphere-visualizer
source .venv/bin/activate
python -m pip check
```

## Notes

- Use Python 3.12 for the pinned quantum application dependencies.
- Keep `.venv/`, `node_modules/`, build outputs, and environment secrets out of Git.
- Configure deployment environment variables through the hosting platform.
- The React landing page and Streamlit application are deployed independently.
