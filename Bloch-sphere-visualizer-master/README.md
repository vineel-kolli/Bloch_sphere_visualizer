
<div align="center">

# � Quantum Bloch Sphere Visualizer

Craft & explore quantum circuits with a polished developer workflow: a **React + Tailwind landing page** on port `3000` that funnels people into an interactive **Streamlit + Qiskit lab** on port `8501`.

</div>

## 📁 Project Structure

```
Bloch-sphere-visualizer-master/
├── landing-page/           # React 18 + Tailwind + Framer Motion landing experience
├── streamlit-app/          # Streamlit quantum circuit builder & Bloch sphere visualizer
├── run.bat                 # Windows helper to launch both apps in dedicated terminals
├── README.md               # You are here
├── .gitignore
└── LICENSE
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+** (for Streamlit + Qiskit)
- **Node.js 18+** and **npm** (for the React landing page)

### 1. Install dependencies

```powershell
# From the repository root

# Python environment (recommended virtual env)
python -m venv .venv
. .\venv\Scripts\Activate.ps1
pip install -r streamlit-app/requirements.txt

# React landing page
cd landing-page
npm install
cd ..
```

### 2. Launch everything (Windows)

```powershell
run.bat
```

Two new terminal windows will appear:

- **Streamlit App** → http://localhost:8501
- **React Landing Page** → http://localhost:3000

Click **“🚀 Start Building”** in the landing page to jump straight into the Streamlit circuit builder.

### Manual start (optional)

```powershell
# Window 1
cd streamlit-app
streamlit run app.py

# Window 2
cd landing-page
npm start
```

## 🧠 What’s Inside

- **Streamlit Quantum Lab** (`streamlit-app/`)
   - Drag-and-drop circuit builder inspired by IBM Quantum Composer
   - OpenQASM synchronisation, statevector simulation, and Bloch sphere animations
   - Qiskit 1.2, Plotly, NumPy, and Streamlit for rapid exploration

- **React Landing Page** (`landing-page/`)
   - Tailwind CSS gradients, glassmorphism, and Framer Motion micro-interactions
   - CTA wired to the Streamlit experience (`http://localhost:8501`)
   - Configured via `tailwind.config.js`, `postcss.config.js`, and `package.json`

## 🛠️ Development Tips

- Streamlit dependencies are pinned in `streamlit-app/requirements.txt`. Regenerate the virtual environment whenever you pull updates.
- Tailwind utilities live in `landing-page/src/index.css`; component logic is in `landing-page/src/App.js`.
- Update the `run.bat` file if you change ports or directory names so both windows launch correctly.

## 📄 License

This project is released under the MIT License. See `LICENSE` for details.
