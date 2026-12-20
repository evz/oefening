import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  base: './', // relative, so it works at a custom domain root and at evz.github.io/oefening/
  plugins: [react()],
  test: { environment: 'node' },
})
