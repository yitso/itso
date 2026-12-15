import { defineConfig } from 'vite'
import { resolve } from 'path'
import { viteStaticCopy } from 'vite-plugin-static-copy'

const viteBase = process.env.VITE_BASE || '/static/itso/dist/'
const normalizedViteBase = viteBase.endsWith('/') ? viteBase : `${viteBase}/`

export default defineConfig({
  root: '.',
  publicDir: false,
  base: normalizedViteBase,
  optimizeDeps: {
    include: ['mermaid']
  },
  build: {
    outDir: 'static/itso/dist',
    emptyOutDir: true,
    sourcemap: false,
    manifest: true,
    rollupOptions: {
      input: {
        folioFonts: resolve(__dirname, 'frontend/folio-fonts.css'),
        thoughtViews: resolve(__dirname, 'frontend/thought-views.js'),
        main: resolve(__dirname, 'frontend/main.js')
      },
      output: {
        manualChunks: {
          mermaid: ['mermaid']
        }
      }
    }
  },
  plugins: [
    viteStaticCopy({
      targets: [
        ...['inter', 'source-serif-4', 'noto-sans-sc', 'jetbrains-mono'].map(font => ({
          src: `node_modules/@fontsource-variable/${font}/LICENSE`,
          dest: `licenses/${font}`
        })),
        { src: 'node_modules/@fontsource/noto-serif-sc/LICENSE', dest: 'licenses/noto-serif-sc' },
        // jQuery
        { src: 'node_modules/jquery/dist/jquery.min.js', dest: 'lib/jquery' },
        // Bootstrap
        { src: 'node_modules/bootstrap/dist/js/bootstrap.min.js', dest: 'lib/bootstrap' },
        { src: 'node_modules/bootstrap/dist/css/bootstrap.min.css', dest: 'lib/bootstrap' },
        // Keep lazy TeX extensions and SVG fonts available offline.
        { src: 'node_modules/mathjax/tex-svg.js', dest: 'lib/mathjax' },
        { src: 'node_modules/mathjax/{input,output,ui,a11y,sre}', dest: 'lib/mathjax' },
        { src: 'node_modules/@mathjax/mathjax-newcm-font/svg', dest: 'lib/mathjax/fonts/mathjax-newcm-font' },
      ]
    })
  ]
})