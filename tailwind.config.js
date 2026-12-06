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
      // Accent backgrounds, borders and bars keep the bright green. A fill that
      // carries small white text uses bg-edina-green-dark for the same reason
      // (white on #00A651 is 3.2:1; on #007A3D it is 5.5:1).
      // Gold text on light backgrounds: #B8892A is 2.6:1 on the pale gold badge.
      // #86631A is 4.6:1 there and 5.5:1 on white. Gold fills and borders are unchanged.
      textColor: {
        'edina-green': '#007A3D',
        'edina-gold-dark': '#86631A',
      },
      fontFamily: {
        heading: ['Barlow Condensed', 'sans-serif'],
        body: ['Inter', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
