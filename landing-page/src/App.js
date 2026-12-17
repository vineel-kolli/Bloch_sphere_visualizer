import { Suspense, useMemo, useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { Environment, Float, PointMaterial, Points, Trail } from "@react-three/drei";
import { motion, useScroll, useTransform } from "framer-motion";

const STREAMLIT_URL = process.env.REACT_APP_STREAMLIT_URL;

const features = [
  {
    title: "Design Quantum Circuits",
    description:
      "Compose elegant multi-qubit circuits with drag-and-drop precision, powered by interactive IBM-inspired tooling.",
    accent: "from-sky-400/40",
    primitive: "cube",
    glow: "#38bdf8"
  },
  {
    title: "Visualize Bloch Dynamics",
    description:
      "Watch qubits dance across immersive Bloch spheres with fluid animations and real-time purity metrics.",
    accent: "from-indigo-400/40",
    primitive: "torus",
    glow: "#a855f7"
  },
  {
    title: "Export & Simulate",
    description:
      "Generate OpenQASM instantly, run simulations, and iterate faster with high-fidelity statevector analytics.",
    accent: "from-emerald-400/40",
    primitive: "sphere",
    glow: "#34d399"
  }
];

const pulseVariants = {
  animate: {
    scale: [1, 1.03, 1],
    opacity: [0.45, 0.72, 0.45],
    transition: {
      duration: 7,
      repeat: Infinity,
      ease: "easeInOut"
    }
  }
};

function QuantumParticles({ count = 600 }) {
  const points = useMemo(() => {
    const positions = new Float32Array(count * 3);
    for (let i = 0; i < count; i += 1) {
      const radius = 3.2 + Math.random() * 4.2;
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      const x = radius * Math.sin(phi) * Math.cos(theta);
      const y = radius * Math.sin(phi) * Math.sin(theta);
      const z = radius * Math.cos(phi);
      positions.set([x, y, z], i * 3);
    }
    return positions;
  }, [count]);

  return (
    <Points positions={points} stride={3} frustumCulled>
      <PointMaterial
        transparent
        color="#38bdf8"
        size={0.036}
        sizeAttenuation
        depthWrite={false}
        opacity={0.62}
      />
    </Points>
  );
}

function OrbitingParticle({ radius, speed, color, pivot }) {
  const ref = useRef();
  useFrame((state) => {
    if (!ref.current) return;
    const elapsed = state.clock.getElapsedTime() * speed;
    ref.current.position.x = Math.cos(elapsed) * radius;
    ref.current.position.z = Math.sin(elapsed) * radius;
    ref.current.position.y = Math.sin(elapsed * 0.8) * 0.32;
  });

  return (
    <group ref={pivot}>
      <Trail
        width={0.16}
        color={color}
        length={6}
        attenuation={(t) => t * 0.25}
      >
        <mesh ref={ref}>
          <sphereGeometry args={[0.11, 32, 32]} />
          <meshStandardMaterial emissive={color} emissiveIntensity={2.6} color={color} toneMapped={false} />
        </mesh>
      </Trail>
    </group>
  );
}

function BlochSphere() {
  const sphereRef = useRef();
  const shellRef = useRef();

  useFrame((_, delta) => {
    if (sphereRef.current) {
      sphereRef.current.rotation.y += delta * 0.25;
      sphereRef.current.rotation.x += delta * 0.03;
    }
    if (shellRef.current) {
      shellRef.current.rotation.y -= delta * 0.12;
    }
  });

  return (
    <group>
      <ambientLight intensity={0.55} />
      <pointLight position={[4, 6, 4]} intensity={4} color="#60a5fa" />
      <pointLight position={[-6, -3, -4]} intensity={3} color="#c084fc" />

      <mesh ref={sphereRef} scale={1.12}>
        <sphereGeometry args={[1.35, 96, 96]} />
        <meshPhysicalMaterial
          clearcoat={1}
          roughness={0.18}
          metalness={0.15}
          transmission={0.7}
          thickness={0.7}
          transparent
          attenuationColor="#38bdf8"
          attenuationDistance={1.8}
          color="#1d4ed8"
          emissive="#38bdf8"
          emissiveIntensity={0.22}
        />
      </mesh>

      <mesh ref={shellRef} scale={1.26}>
        <sphereGeometry args={[1.4, 48, 48]} />
        <meshBasicMaterial color="#1a2747" wireframe opacity={0.35} transparent />
      </mesh>

      <Float speed={2.2} rotationIntensity={0} floatIntensity={0.7}>
        <group>
          <OrbitingParticle radius={1.8} speed={0.85} color="#22d3ee" />
          <OrbitingParticle radius={2.25} speed={0.65} color="#c4b5fd" />
        </group>
      </Float>

      <QuantumParticles />
    </group>
  );
}

function BlochSphereCanvas() {
  return (
    <div className="relative aspect-square w-full max-w-[360px] sm:max-w-[460px] lg:max-w-[540px] 2xl:max-w-[600px]">
      <motion.div
        variants={pulseVariants}
        animate="animate"
        className="absolute -bottom-16 -left-14 h-56 w-56 rounded-full bg-sky-400/20 blur-3xl"
        aria-hidden
      />
      <motion.div
        variants={pulseVariants}
        animate="animate"
        className="absolute -right-14 -top-16 h-60 w-60 rounded-full bg-purple-500/20 blur-3xl"
        aria-hidden
      />

      <Canvas
        shadows
        dpr={[1, 1.6]}
        camera={{ position: [0, 0, 4.45], fov: 41 }}
        gl={{ antialias: true }}
      >
        <Suspense fallback={null}>
          <Environment preset="night" />
          <BlochSphere />
        </Suspense>
      </Canvas>

      <div className="orbital-glow" aria-hidden />
    </div>
  );
}

function FeaturePrimitive({ type, color }) {
  const ref = useRef();
  useFrame((_, delta) => {
    if (!ref.current) return;
    ref.current.rotation.x += delta * 0.4;
    ref.current.rotation.y += delta * 0.6;
  });

  const geometry = useMemo(() => {
    switch (type) {
      case "torus":
        return <torusKnotGeometry args={[0.48, 0.17, 128, 32]} />;
      case "sphere":
        return <icosahedronGeometry args={[0.58, 1]} />;
      default:
        return <boxGeometry args={[1.05, 1.05, 1.05]} />;
    }
  }, [type]);

  return (
    <mesh ref={ref} castShadow>
      {geometry}
      <meshStandardMaterial
        color={color}
        metalness={0.6}
        roughness={0.2}
        emissive={color}
        emissiveIntensity={1.9}
        transparent
        opacity={0.9}
      />
    </mesh>
  );
}

function FeaturePrimitiveCanvas({ primitive, glow }) {
  return (
    <Canvas dpr={[1, 1.5]} camera={{ position: [0, 0, 4], fov: 55 }}>
      <Suspense fallback={null}>
        <Float speed={2.5} rotationIntensity={1.6} floatIntensity={1.4}>
          <FeaturePrimitive type={primitive} color={glow} />
        </Float>
        <ambientLight intensity={0.7} />
        <pointLight position={[2, 2, 4]} intensity={4} color={glow} />
      </Suspense>
    </Canvas>
  );
}

function HolographicFeatureCard({ feature, index }) {
  return (
    <motion.article
      key={feature.title}
      initial={{ opacity: 0, y: 32, rotateX: 4 }}
      whileInView={{ opacity: 1, y: 0, rotateX: 0 }}
      viewport={{ once: true, amount: 0.35 }}
      transition={{ duration: 0.65, delay: index * 0.1, ease: [0.16, 1, 0.3, 1] }}
      className="feature-card p-6 sm:p-7"
    >
      <div className={`pointer-events-none absolute -left-14 top-0 h-52 w-52 bg-gradient-to-br ${feature.accent} to-transparent opacity-50 blur-3xl`} />
      <div className="relative grid gap-3.5">
        <div className="relative h-24 overflow-hidden rounded-2xl bg-slate-900/40 sm:h-28">
          <FeaturePrimitiveCanvas primitive={feature.primitive} glow={feature.glow} />
          <div className="absolute inset-0 bg-gradient-to-br from-white/10 via-transparent to-transparent mix-blend-screen" />
        </div>
        <div className="font-display text-xs uppercase tracking-[0.3em] text-sky-200/80">Feature</div>
        <h3 className="text-xl font-semibold text-slate-50 sm:text-2xl">{feature.title}</h3>
        <p className="text-sm leading-relaxed text-slate-200/85">{feature.description}</p>
      </div>
    </motion.article>
  );
}

function HeroSection({ onStart }) {
  const containerRef = useRef(null);
  const { scrollYProgress } = useScroll({ target: containerRef, offset: ["start start", "end center"] });
  const parallaxY = useTransform(scrollYProgress, [0, 1], [0, -100]);
  const blurOpacity = useTransform(scrollYProgress, [0, 1], [1, 0.45]);

  return (
    <section
      ref={containerRef}
      className="relative flex w-full flex-col items-center gap-10 py-6 sm:py-8 lg:flex-row lg:items-center lg:justify-between lg:gap-8 lg:py-10 xl:gap-12"
    >
      <motion.div
        style={{ y: parallaxY }}
        className="relative flex w-full min-w-0 flex-col items-center gap-5 text-center sm:gap-6 lg:w-[54%] lg:items-start lg:text-left"
      >
        <motion.span
          initial={{ opacity: 0, y: -14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.85, ease: "easeOut" }}
          className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-1.5 text-[11px] font-semibold uppercase tracking-[0.32em] text-slate-100/85 backdrop-blur"
        >
          Experience quantum creativity
        </motion.span>

        <motion.h1
          initial={{ opacity: 0, y: 36 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1.05, ease: [0.16, 1, 0.3, 1] }}
          className="hero-title font-display bg-gradient-to-r from-sky-400 via-cyan-200 to-purple-500 bg-clip-text text-4xl font-semibold uppercase leading-[1.08] tracking-wide text-transparent sm:text-5xl xl:text-[3.85rem] 2xl:text-[4.25rem]"
        >
          Quantum Bloch Sphere
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.95, delay: 0.12, ease: "easeOut" }}
          className="max-w-2xl text-base leading-relaxed text-slate-200/90 sm:text-lg 2xl:text-xl"
        >
          Build, simulate, and visualize qubit evolution with cinematic clarity. Designed for explorers, educators, and quantum pioneers ready to sculpt the future.
        </motion.p>

        <motion.button
          className="glass-button mt-1"
          whileHover={{ scale: 1.04, rotate: -0.5 }}
          whileTap={{ scale: 0.97 }}
          animate={{
            boxShadow: [
              "0 18px 40px rgba(56,189,248,0.24)",
              "0 20px 50px rgba(168,85,247,0.24)",
              "0 18px 40px rgba(56,189,248,0.24)"
            ]
          }}
          transition={{ duration: 1.8, repeat: Infinity, ease: "easeInOut" }}
          onClick={onStart}
        >
          <span className="text-lg leading-none">🚀</span>
          <span className="text-xs font-semibold sm:text-sm">Start Building</span>
        </motion.button>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.85, delay: 0.35, ease: "easeOut" }}
          className="flex flex-wrap items-center justify-center gap-x-5 gap-y-2 pt-1 text-xs text-slate-300/80 sm:text-sm lg:justify-start"
        >
          <div className="flex items-center gap-2">
            <span className="h-1.5 w-1.5 rounded-full bg-sky-300" /> Instant Streamlit launch
          </div>
          <div className="flex items-center gap-2">
            <span className="h-1.5 w-1.5 rounded-full bg-purple-300" /> Tailwind · Framer Motion · Three.js
          </div>
          <div className="flex items-center gap-2">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-300" /> Built for modern browsers
          </div>
        </motion.div>
      </motion.div>

      <motion.div
        style={{ opacity: blurOpacity }}
        className="relative flex w-full min-w-0 items-center justify-center lg:w-[46%] lg:justify-end"
      >
        <BlochSphereCanvas />
      </motion.div>
    </section>
  );
}

function FeaturesSection() {
  return (
    <section className="quantum-section">
      <div className="section-heading">Capabilities</div>
      <div className="flex flex-col gap-3">
        <h2 className="text-3xl font-semibold tracking-tight text-slate-50 sm:text-4xl">
          Orchestrate qubits with holographic clarity.
        </h2>
        <p className="max-w-2xl text-sm leading-relaxed text-slate-200/80 sm:text-base">
          Unlock a cinematic toolbox for designing, simulating, and exporting quantum experiences. Each feature is crafted to keep you in a state of inspired flow while your circuits come alive in luminous 3D.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-3 lg:gap-7">
        {features.map((feature, index) => (
          <HolographicFeatureCard feature={feature} index={index} key={feature.title} />
        ))}
      </div>
    </section>
  );
}

function CallToAction({ onStart }) {
  return (
    <section className="relative w-full overflow-hidden rounded-[32px] border border-white/10 bg-white/5 px-6 py-10 shadow-[0_32px_70px_rgba(15,23,42,0.45)] backdrop-blur-3xl sm:px-8 sm:py-12 lg:px-10">
      <div className="absolute inset-0 bg-gradient-to-r from-sky-400/10 via-transparent to-purple-500/20" aria-hidden />
      <div className="relative flex flex-col gap-5 text-center sm:text-left">
        <div className="section-heading">Launch</div>
        <h2 className="text-2xl font-semibold tracking-tight text-slate-50 sm:text-4xl">
          Ready to sculpt your next quantum experience?
        </h2>
        <p className="text-sm leading-relaxed text-slate-200/80 sm:max-w-2xl sm:text-base">
          Drop into the Streamlit workspace instantly. Design Bloch trajectories, export OpenQASM, and iterate with lightning-fast feedback.
        </p>
        <div className="flex flex-col items-center gap-4 pt-1 sm:flex-row">
          <motion.button
            className="glass-button"
            whileHover={{ scale: 1.04, rotate: 0.25 }}
            whileTap={{ scale: 0.97 }}
            onClick={onStart}
          >
            <span className="text-lg leading-none">🚀</span>
            <span className="text-xs font-semibold sm:text-sm">Start Building</span>
          </motion.button>
          <span className="text-xs text-slate-300/70 sm:text-sm">
            Opens the interactive quantum workspace in a new tab.
          </span>
        </div>
      </div>
    </section>
  );
}

function StarfieldBackdrop() {
  const { scrollY } = useScroll();
  const translateY = useTransform(scrollY, [0, 1200], [0, -100]);

  const starPositions = useMemo(() => {
    const count = 1200;
    const positions = new Float32Array(count * 3);
    for (let i = 0; i < count; i += 1) {
      positions[i * 3] = (Math.random() - 0.5) * 10;
      positions[i * 3 + 1] = (Math.random() - 0.5) * 10;
      positions[i * 3 + 2] = (Math.random() - 0.5) * 8;
    }
    return positions;
  }, []);

  return (
    <motion.div
      aria-hidden
      className="pointer-events-none fixed inset-0 -z-10"
      style={{ y: translateY, opacity: 0.75 }}
    >
      <Canvas dpr={[1, 1.4]} camera={{ position: [0, 0, 4], fov: 50 }}>
        <Suspense fallback={null}>
          <Points positions={starPositions} stride={3} frustumCulled>
            <PointMaterial transparent color="#0ea5e9" size={0.025} sizeAttenuation depthWrite={false} opacity={0.55} />
          </Points>
        </Suspense>
      </Canvas>
    </motion.div>
  );
}

export default function App() {
  const handleStart = () => {
    if (!STREAMLIT_URL) {
      alert("The quantum workspace URL has not been configured yet.");
      return;
    }

    window.open(STREAMLIT_URL, "_blank", "noopener,noreferrer");
  };

  return (
    <div className="relative min-h-screen w-full overflow-x-hidden bg-slate-950 text-white">
      <StarfieldBackdrop />
      <div className="absolute inset-0 quantum-grid opacity-80" aria-hidden />

      <main className="relative z-10 flex w-full flex-col gap-14 px-5 pb-14 pt-6 sm:gap-16 sm:px-7 sm:pt-8 lg:gap-20 lg:px-10 lg:pt-10">
        <HeroSection onStart={handleStart} />
        <FeaturesSection />
        <CallToAction onStart={handleStart} />
      </main>

      <footer className="relative z-10 flex w-full flex-col items-center justify-between gap-3 border-t border-white/10 px-5 py-8 text-xs text-slate-400 sm:flex-row sm:px-7 sm:text-sm lg:px-10">
        <span>
          © {new Date().getFullYear()} Quantum Bloch Sphere. Crafted with React, Tailwind, Framer Motion, and Three.js.
        </span>
        <span className="text-slate-500/80">
          Explore the quantum workspace using the Start Building button.
        </span>
      </footer>
    </div>
  );
}