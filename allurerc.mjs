// Allure 3 report settings (make report). The report covers the backend (pytest) and the page
// (Vitest) in one place, grouped by test layer, then story, then acceptance criterion.
import { defineConfig } from 'allure'

export default defineConfig({
  name: 'CommunityConnect tests',
  output: './allure-report',
  plugins: {
    awesome: {
      options: {
        reportName: 'CommunityConnect tests',
        reportLanguage: 'en',
        groupBy: ['parentSuite', 'feature', 'story'],
      },
    },
  },
})
