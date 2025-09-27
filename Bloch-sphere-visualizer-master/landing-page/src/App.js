import { useState } from "react";
import { motion } from "framer-motion";

const features = [
  {
    title: "Design Quantum Circuits",
    description:
      "Compose elegant multi-qubit circuits with drag-and-drop precision, powered by interactive IBM-inspired tooling.",
    accent: "from-sky-400/40",
    icon: "🧭"
  },
  {
    title: "Visualize Bloch Dynamics",
    description:
      "Watch qubits dance across immersive Bloch spheres with fluid animations and real-time purity metrics.",
    accent: "from-indigo-400/40",
    icon: "🌀"
  },
  {
    title: "Export & Simulate",
    description:
      "Generate OpenQASM instantly, run simulations, and iterate faster with high-fidelity statevector analytics.",
    accent: "from-emerald-400/40",
    icon: "🚀"
  }
];

const pulseVariants = {
  animate: {
    scale: [1, 1.05, 1],
    opacity: [0.4, 0.65, 0.4],
    transition: {
      duration: 8,
      repeat: Infinity,
      ease: "easeInOut"
    }
  }
};

const cardVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: (i) => ({
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.6,
      delay: i * 0.12,
      ease: [0.16, 1, 0.3, 1]
    }
  })
};

export default function App() {
  const [started, setStarted] = useState(false);

  const handleStart = () => {
    setStarted(true);
  };

  if (started) {
    return (
      <iframe
        src="http://localhost:8501"
        title="Quantum Bloch Sphere Streamlit App"
        className="fixed inset-0 h-screen w-screen border-0"
        style={{ width: "100vw", height: "100vh", border: "none", margin: 0, padding: 0 }}
        allow="clipboard-write; accelerometer; gyroscope"
      />
    );
  }

  return (
    <div className="min-h-screen w-full overflow-x-hidden bg-slate-950 text-white">
      <div className="relative isolate">
        <div className="absolute inset-0 hero-gradient opacity-90" aria-hidden="true" />
        <div className="absolute inset-0 grid-overlay" aria-hidden="true" />

        <main className="relative z-10 mx-auto flex min-h-screen max-w-6xl flex-col gap-16 px-6 pb-24 pt-20 sm:px-10 lg:px-14">
          <header className="flex flex-1 flex-col-reverse items-center justify-between gap-14 lg:flex-row">
            <div className="flex max-w-2xl flex-col items-center gap-8 text-center lg:items-start lg:text-left">
              <motion.span
                initial={{ opacity: 0, y: -16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.9, ease: "easeOut" }}
                className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-sm font-medium uppercase tracking-widest text-white/80 backdrop-blur"
              >
                Experience quantum creativity
              </motion.span>

              <motion.h1
                initial={{ opacity: 0, y: 40 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 1.1, ease: [0.16, 1, 0.3, 1] }}
                className="hero-title bg-gradient-to-r from-sky-300 via-cyan-200 to-purple-300 bg-clip-text text-5xl font-bold uppercase tracking-tight text-transparent sm:text-6xl lg:text-7xl"
              >
                Quantum Bloch Sphere
              </motion.h1>

              <motion.p
                initial={{ opacity: 0, y: 40 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 1, delay: 0.15, ease: "easeOut" }}
                className="text-lg text-slate-200/90 sm:text-xl"
              >
                Build, simulate, and visualize qubit evolution with cinematic clarity. Designed for explorers,
                educators, and quantum pioneers ready to sculpt the future.
              </motion.p>

              <motion.button
                className="neon-button"
                whileHover={{ scale: 1.05, rotate: -1 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleStart}
              >
                <span className="mr-2 text-xl">🚀</span>
                Start Building
              </motion.button>

              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.8, delay: 0.4, ease: "easeOut" }}
                className="flex flex-wrap items-center justify-center gap-6 text-sm text-slate-300/80 lg:justify-start"
              >
                <div className="flex items-center gap-2">
                  <span className="text-sky-300">●</span> Instant Streamlit launch
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-purple-300">●</span> Tailwind + Framer Motion
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-emerald-300">●</span> Built for modern browsers
                </div>
              </motion.div>
            </div>

            <div className="relative w-full max-w-xl">
              <motion.div
                variants={pulseVariants}
                animate="animate"
                className="absolute -left-8 -top-8 h-56 w-56 rounded-full bg-sky-400/20 blur-xl"
              />
              <motion.div
                variants={pulseVariants}
                animate="animate"
                className="absolute -bottom-10 -right-6 h-64 w-64 rounded-full bg-indigo-500/20 blur-2xl"
              />

              <motion.div
                initial={{ opacity: 0, scale: 0.92 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.8, ease: [0.22, 1, 0.36, 1] }}
                className="relative overflow-hidden rounded-[2.5rem] border border-white/15 bg-white/10 p-8 backdrop-blur-xl"
              >
                <div className="absolute inset-0 bg-gradient-to-tr from-sky-400/10 via-transparent to-purple-500/20" />
                <div className="relative flex flex-col gap-6">
                  <motion.h2
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.2, duration: 0.6, ease: "easeOut" }}
                    className="text-3xl font-semibold text-slate-100"
                  >
                    Craft immersive qubit journeys.
                  </motion.h2>
                  <motion.p
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.32, duration: 0.6, ease: "easeOut" }}
                    className="text-slate-200/80"
                  >
                    Drag gates, sync OpenQASM, animate Bloch states, and export results with a single click.
                  </motion.p>

                  <motion.div
                    className="grid grid-cols-2 gap-4 text-sm text-slate-100/90"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.45, duration: 0.6, ease: "easeOut" }}
                  >
                    <div className="rounded-2xl bg-slate-900/60 p-4 shadow-inner shadow-sky-500/10">
                      <div className="text-xs uppercase tracking-wide text-sky-300">Bloch Purity</div>
                      <div className="text-2xl font-semibold">0.982</div>
                    </div>
                    <div className="rounded-2xl bg-slate-900/60 p-4 shadow-inner shadow-purple-500/10">
                      <div className="text-xs uppercase tracking-wide text-purple-300">Gate Depth</div>
                      <div className="text-2xl font-semibold">12</div>
                    </div>
                  </motion.div>
                </div>
              </motion.div>
            </div>
          </header>

          <section className="grid gap-6 md:grid-cols-3">
            {features.map((feature, index) => (
              <motion.article
                key={feature.title}
                variants={cardVariants}
                initial="hidden"
                whileInView="visible"
                viewport={{ once: true, amount: 0.4 }}
                custom={index}
                className="feature-card p-6"
              >
                <div className={`pointer-events-none absolute -right-10 -top-10 h-32 w-32 rounded-full bg-gradient-to-br ${feature.accent} to-transparent opacity-60 blur-2xl`} />
                <div className="relative flex flex-col gap-4">
                  <span className="text-3xl drop-shadow">{feature.icon}</span>
                  <h3 className="text-xl font-semibold text-white/90">{feature.title}</h3>
                  <p className="text-sm leading-relaxed text-slate-200/90">{feature.description}</p>
                </div>
              </motion.article>
            ))}
          </section>
        </main>

        <footer className="relative z-10 mx-auto flex w-full max-w-5xl flex-col items-center justify-between gap-4 px-6 pb-12 text-xs text-slate-400 sm:flex-row sm:text-sm">
          <span>© {new Date().getFullYear()} Quantum Bloch Sphere. Crafted with React, Tailwind, and Framer Motion.</span>
          <span className="text-slate-500/80">
            Need the builder? Visit <span className="text-sky-300">localhost:8501</span>
          </span>
        </footer>
      </div>
    </div>
  );
}
