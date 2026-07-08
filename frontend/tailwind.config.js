/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["IBM Plex Sans KR", "sans-serif"],
      },
      colors: {
        panel: "#111827",
        accent: "#3dd9b4",
        alarm: "#ff6b6b",
        caution: "#f5b342",
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(148, 163, 184, 0.12), 0 30px 80px rgba(15, 23, 42, 0.45)",
      },
    },
  },
  plugins: [],
}
