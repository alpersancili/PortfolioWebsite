/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: ["./templates/**/*.html", "./portfolio/**/*.py", "./static/js/**/*.js"],
  theme: {
    extend: {
      colors: { accent: "#2563EB" },
      maxWidth: { prose: "70ch" },
    },
  },
  plugins: [],
};
