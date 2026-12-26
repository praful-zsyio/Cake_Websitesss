/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        cream: '#F5F4EE',
        butter: '#D8F23C',
        paper: '#E8E5DB',
        cocoa: '#18191B',
      },
      fontFamily: {
        display: ['Archivo', 'sans-serif'],
        body: ['Figtree', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
