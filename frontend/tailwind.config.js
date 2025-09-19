/** @type {import('tailwindcss').Config} */
export const content = [
  "./**/*.html",
  "./**/*.js",
  "!./node_modules/**/*" // Exclude node_modules explicitly
];
export const theme = {
  extend: {},
};
export const plugins = [];