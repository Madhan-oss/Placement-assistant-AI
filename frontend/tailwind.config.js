/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eef4ff",
          100: "#d9e6ff",
          200: "#bcd1ff",
          300: "#8fb3ff",
          400: "#5c8cff",
          500: "#3366ff",
          600: "#1f47e0",
          700: "#1936b3",
          800: "#172d8c",
          900: "#16287a",
        },
      },
    },
  },
  plugins: [],
};
