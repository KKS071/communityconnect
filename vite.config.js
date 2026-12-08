// The page (ADR 0005; S-1 FA-1, D21). Built into web/dist and served by FastAPI at /app/.
// During development the Vite dev server forwards the API paths to the app, so no CORS is needed.
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const repoRoot = fileURLToPath(new URL('.', import.meta.url))
const api = process.env.VITE_API_BASE || 'http://127.0.0.1:8000'

export default defineConfig({
  root: 'web',
  base: '/app/',
  plugins: [react()],
  build: { outDir: 'dist', emptyOutDir: true },
  server: {
    proxy: { '/admin': api, '/communities': api, '/requests': api, '/payment-runs': api },
  },
  test: {
    root: repoRoot,
    environment: 'jsdom',
    // The characterization tests (5a) call the data module, which calls a running API since 5b;
    // they run only with `npm run test:characterization` (CHARACTERIZATION=1, VITE_API_BASE set).
    include: process.env.CHARACTERIZATION
      ? ['tests/characterization/**/*.test.{js,jsx}']
      : ['web/src/**/*.test.{js,jsx}'],
    // Allure (make report): ALLURE=1 adds the Allure reporter; results go to allure-results/.
    ...(process.env.ALLURE
      ? {
          setupFiles: ['allure-vitest/setup'],
          reporters: ['default', ['allure-vitest/reporter', { resultsDir: 'allure-results' }]],
        }
      : {}),
    coverage: {
      provider: 'v8',
      include: ['web/src/**/*.{js,jsx}'],
      exclude: ['web/src/**/*.test.{js,jsx}', 'web/src/main.jsx', 'web/src/test/**'],
      thresholds: { lines: 80 }, // handout 6a: the page's coverage gate
    },
  },
})
