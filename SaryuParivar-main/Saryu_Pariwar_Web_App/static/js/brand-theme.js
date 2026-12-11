/* Maps Tailwind utility colours to the Saryu Parivar brand palette. */
window.tailwind = window.tailwind || {};
tailwind.config = {
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: '#EA6A1A',
          dark: '#C8520E',
          secondary: '#2B4C7E',
          surface: '#FFF6EF',
          card: '#FFFCF9',
          ink: '#1E242B',
          muted: '#5C6672',
          border: '#E8DFD6',
          success: '#1E7E48',
          soft: '#FFF3EB',
        },
        /* Remap orange utilities so existing templates pick up the new primary. */
        orange: {
          50: '#FFF7ED',
          100: '#FFE4D1',
          200: '#FEC9A6',
          300: '#F7A66A',
          400: '#F08A3C',
          500: '#EA6A1A',
          600: '#EA6A1A',
          700: '#C8520E',
          800: '#A3440C',
          900: '#7C340A',
        },
        emerald: {
          50: '#E8F6EE',
          100: '#D1EDDC',
          500: '#1E7E48',
          600: '#1E7E48',
          700: '#18653A',
          800: '#1E7E48',
        },
      },
    },
  },
};
