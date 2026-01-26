/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#f0f5fa',
          100: '#dae5f2',
          200: '#b8cfe6',
          300: '#8ab1d5',
          400: '#5a8fc1',
          500: '#3d73a8',
          600: '#1E3A5F', // Main primary
          700: '#1a3252',
          800: '#162a44',
          900: '#12223a',
        },
        gold: {
          400: '#E5C158',
          500: '#D4AF37', // Accent gold
          600: '#B8972F',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        serif: ['Merriweather', 'Georgia', 'serif'],
      },
    },
  },
  plugins: [],
}

