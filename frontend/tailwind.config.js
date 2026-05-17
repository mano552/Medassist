import daisyui from 'daisyui'

/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: "#03045e",      // Deep Twilight
        teal: "#0077b6",         // Bright Teal Blue
        turquoise: "#00b4d8",    // Turquoise Surf
        frost: "#90e0ef",        // Frosted Blue
        cyan: "#caf0f8",         // Light Cyan
      }
    },
  },
  plugins: [daisyui],
  daisyui: {
    themes: ["light"],
  },
}