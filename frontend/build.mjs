import * as esbuild from 'esbuild'

const options = {
  entryPoints: ['src/main.jsx'], outfile: 'dist/app.js', bundle: true, minify: true,
  format: 'iife', jsx: 'automatic', define: { 'process.env.NODE_ENV': '"production"' },
}

if (process.argv.includes('--serve')) {
  const ctx = await esbuild.context(options)
  await ctx.watch()
  const { port } = await ctx.serve({ servedir: '.', port: 5173 })
  console.log(`BriefReady: http://localhost:${port}`)
} else {
  await esbuild.build(options)
}
