export async function copyText(text) {
  try { await navigator.clipboard.writeText(text); return true } catch { /* file:// fallback below */ }
  const t = document.createElement('textarea')
  t.value = text
  document.body.appendChild(t)
  t.select()
  let ok = false
  try { ok = document.execCommand('copy') } catch { ok = false }
  t.remove()
  return ok
}

const fileName = (s) => (s || 'project').replace(/[^\p{L}\p{M}\p{N} _-]/gu, '').trim() || 'project'

function download(blob, name) {
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = name
  document.body.appendChild(a)
  a.click()
  a.remove()
  setTimeout(() => URL.revokeObjectURL(a.href), 1000)
}

export function downloadCSV(name, rows) {
  const cell = (v) => {
    let s = String(v ?? '')
    if (/^[=+\-@]/.test(s)) s = "'" + s // stop spreadsheet formula injection
    return `"${s.replace(/"/g, '""')}"`
  }
  download(new Blob(['\ufeff' + rows.map((r) => r.map(cell).join(',')).join('\r\n')], { type: 'text/csv;charset=utf-8' }), fileName(name) + '.csv')
}

// Draws the text on A4 canvases (so every language renders) and wraps them in a PDF.
export function downloadPDF(name, text) {
  const W = 1240, H = 1754, M = 110, LH = 36
  const pages = []
  let ctx, y
  const newPage = () => {
    const c = document.createElement('canvas')
    c.width = W; c.height = H
    ctx = c.getContext('2d')
    ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H)
    ctx.fillStyle = '#14103a'; ctx.textBaseline = 'top'
    pages.push(c); y = M
  }
  newPage()
  for (const para of text.split('\n')) {
    const heading = /^(PROJECT BRIEF|(\d\. )?[A-Z][A-Z ()]{5,}$)/.test(para)
    const font = `${heading ? 'bold ' : ''}24px "Source Sans 3", Arial, sans-serif`
    ctx.font = font
    const lines = []
    let line = ''
    for (const word of para.split(' ')) {
      const next = line ? line + ' ' + word : word
      if (ctx.measureText(next).width <= W - 2 * M) { line = next; continue }
      if (line) lines.push(line)
      line = ''
      for (const ch of word) {
        if (ctx.measureText(line + ch).width > W - 2 * M) { lines.push(line); line = '' }
        line += ch
      }
    }
    lines.push(line)
    for (const l of lines) {
      if (y + LH > H - M) newPage()
      ctx.font = font; ctx.fillStyle = '#14103a'
      ctx.fillText(l, M, y)
      y += LH
    }
  }
  const enc = new TextEncoder()
  const parts = [], offsets = []
  let len = 0
  const push = (d) => { const b = typeof d === 'string' ? enc.encode(d) : d; parts.push(b); len += b.length }
  const obj = (n, body, stream) => {
    offsets[n] = len
    push(`${n} 0 obj\n${body}\n`)
    if (stream) { push('stream\n'); push(stream); push('\nendstream\n') }
    push('endobj\n')
  }
  push('%PDF-1.4\n')
  obj(1, '<</Type/Catalog/Pages 2 0 R>>')
  obj(2, `<</Type/Pages/Count ${pages.length}/Kids[${pages.map((_, i) => `${3 + i * 3} 0 R`).join(' ')}]>>`)
  pages.forEach((c, i) => {
    const n = 3 + i * 3
    const jpg = Uint8Array.from(atob(c.toDataURL('image/jpeg', 0.92).split(',')[1]), (ch) => ch.charCodeAt(0))
    const draw = 'q 595 0 0 842 0 0 cm /I Do Q'
    obj(n, `<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Resources<</XObject<</I ${n + 2} 0 R>>>>/Contents ${n + 1} 0 R>>`)
    obj(n + 1, `<</Length ${draw.length}>>`, draw)
    obj(n + 2, `<</Type/XObject/Subtype/Image/Width ${W}/Height ${H}/ColorSpace/DeviceRGB/BitsPerComponent 8/Filter/DCTDecode/Length ${jpg.length}>>`, jpg)
  })
  const xref = len, count = 3 + pages.length * 3
  push(`xref\n0 ${count}\n0000000000 65535 f \n`)
  for (let n = 1; n < count; n++) push(String(offsets[n]).padStart(10, '0') + ' 00000 n \n')
  push(`trailer\n<</Size ${count}/Root 1 0 R>>\nstartxref\n${xref}\n%%EOF`)
  download(new Blob(parts, { type: 'application/pdf' }), fileName(name) + '.pdf')
}
