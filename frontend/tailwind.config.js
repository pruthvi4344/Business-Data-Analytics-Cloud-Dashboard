/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          950: "#0a0e1a",
          900: "#0d1220",
          800: "#121a2e",
          700: "#1a2540",
          600: "#243055",
        },
        cyan: {
          400: "#38e2e0",
          500: "#22c4d4",
          600: "#159fb0",
        },
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
