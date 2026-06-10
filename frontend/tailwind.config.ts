import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: "#16302b",
        cream: "#f7f4ec",
        leaf: "#397565",
        mint: "#dcece5",
        coral: "#e98568",
        sun: "#f3c969",
      },
      boxShadow: {
        card: "0 18px 45px rgba(39, 73, 65, 0.09)",
      },
    },
  },
  plugins: [],
};

export default config;
