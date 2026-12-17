/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./public/index.html",
    "./src/**/*.{js,jsx,ts,tsx}"
  ],
  theme: {
    extend: {
      colors: {
        quantum: {
          100: "#D4F1FF",
          200: "#A6E0FF",
          500: "#38BDF8",
          600: "#2563EB",
          700: "#1D4ED8",
          800: "#1E3A8A"
        }
      },
      fontFamily: {
        display: ['"Orbitron"', '"Inter"', 'system-ui', 'sans-serif'],
        body: ['"Inter"', 'system-ui', 'sans-serif'],
        mono: ['"Fira Code"', 'monospace']
      },
      boxShadow: {
        aurora: "0 0 60px rgba(56, 189, 248, 0.35)",
        focus: "0 0 0 4px rgba(59, 130, 246, 0.25)"
      },
      backgroundImage: {
        'quantum-grid': "radial-gradient(circle at 20% 20%, rgba(59,130,246,0.18), transparent 40%), radial-gradient(circle at 80% 0%, rgba(14,165,233,0.2), transparent 45%), radial-gradient(circle at 50% 80%, rgba(167,139,250,0.18), transparent 40%)"
      }
    }
  },
  plugins: []
};
