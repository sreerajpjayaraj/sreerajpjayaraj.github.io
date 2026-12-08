/** @type {import("tailwindcss").Config} */
import typography from "@tailwindcss/typography";

export default {
  content: ["./src/**/*.{astro,html,js,jsx,md,mdx,svelte,ts,tsx,vue}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#eef8ff",
          100: "#d9effe",
          200: "#bce2fe",
          300: "#8ecffd",
          400: "#58b3fa",
          500: "#2563eb",
          600: "#1d4ed8",
          700: "#1e40af",
          800: "#1e3a8a",
          900: "#172554",
          950: "#0b152e",
        },
      },
      fontFamily: {
        sans: ["Verdana", "Geneva", "Tahoma", "sans-serif"],
        display: ["Verdana", "Geneva", "Tahoma", "sans-serif"],
      },
    },
  },
  plugins: [typography],
};