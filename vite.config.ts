import { defineConfig } from 'vite';

// GitHub Pages serves the project site under /todo-app-4/, so assets must resolve from there.
export default defineConfig({
  base: '/todo-app-4/',
});
