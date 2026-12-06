/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'edina-forest':      '#0F3A25',
        'edina-green':       '#00A651',
        'edina-green-dark':  '#007A3D',
        'edina-green-light': '#E8F5EC',
        'edina-gold':        '#D4A437',
        'edina-gold-dark':   '#B8892A',
      },
      // Green text uses the darker green: #00A651 on white is 3.2:1 contrast,
      // below the 4.5:1 standard for normal text. #007A3D is 5.4:1.
      // Backgrounds, borders and buttons keep the bright green.
      textColor: {
        'edina-green': '#007A3D',
      },
      fontFamily: {
        heading: ['Barlow Condensed', 'sans-serif'],
        body: ['Inter', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
