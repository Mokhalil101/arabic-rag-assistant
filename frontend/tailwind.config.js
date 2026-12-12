/** 50% white / 30% forest / 20% sand */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        forest: "#0f4454",
        sand: "#cab5a7",
        ink: "#171717",
        muted: "#666666",
        line: "#E5E7EB",
      },
      fontFamily: {
        sans: ['"IBM Plex Sans Arabic"', "Cairo", '"Noto Sans Arabic"', "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
