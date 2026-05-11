import typography from '@tailwindcss/typography'

/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#1565C0', // Blue-800
        },
        secondary: {
          DEFAULT: '#2E7D32', // Green-800
        },
        accent: {
          DEFAULT: '#FF8F00', // Amber-800
        }
      }
    },
  },
  plugins: [
    typography,
  ],
}
