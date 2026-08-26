/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        slate: {
          950: "#070b14",
          900: "#0b1220",
          850: "#10192d",
          800: "#16233b",
          700: "#223554"
        },
        risk: {
          low: "#10b981",     // Emerald
          medium: "#f59e0b",  // Amber
          high: "#f97316",    // Orange
          critical: "#ef4444" // Red
        }
      }
    },
  },
  plugins: [],
}
