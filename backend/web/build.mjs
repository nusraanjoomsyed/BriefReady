// Builds the frontend with the backend bridge. Run from the frontend folder's install.
import { createRequire } from 'node:module'
import { cpSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const frontend = path.resolve(here, '../../frontend')
const esbuild = createRequire(path.join(frontend, 'package.json'))('esbuild')

await esbuild.build({
  entryPoints: [path.join(frontend, 'src/main.jsx')],
  outfile: path.join(here, 'dist/app.js'),
  bundle: true, minify: true, format: 'iife', jsx: 'automatic',
  define: { 'process.env.NODE_ENV': '"production"' },
  plugins: [{
    name: 'backend-bridge',
    setup(b) {
      b.onResolve({ filter: /services\/analyzer\.js$/ }, (a) =>
        a.importer.includes(`${path.sep}pages${path.sep}`) ? { path: path.join(here, 'analyzer.bridge.js') } : null)
    },
  }],
})
// docs/ is the GitHub Pages copy of the same app
const docs = path.resolve(here, '../../docs')
mkdirSync(path.join(docs, 'dist'), { recursive: true })
cpSync(path.join(here, 'dist/app.js'), path.join(docs, 'dist/app.js'))
cpSync(path.join(frontend, 'styles.css'), path.join(docs, 'styles.css'))
cpSync(path.join(frontend, 'assets'), path.join(docs, 'assets'), { recursive: true })
const html = readFileSync(path.join(frontend, 'index.html'), 'utf8')
writeFileSync(path.join(docs, 'index.html'),
  html.replace('<script src="dist/app.js">', '<script src="config.js"></script>\n  <script src="dist/app.js">'))
writeFileSync(path.join(docs, '.nojekyll'), '')
if (!existsSync(path.join(docs, 'config.js'))) { // never overwrite the address you set
  writeFileSync(path.join(docs, 'config.js'),
    "// Paste your Render address between the quotes, e.g. 'https://briefready-abcd.onrender.com'\nwindow.BRIEFREADY_API = ''\n")
}
console.log('Built backend/web/dist/app.js and docs/')
