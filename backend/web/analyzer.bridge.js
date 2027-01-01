// Takes the place of frontend/src/services/analyzer.js at build time.
// The frontend source is not edited.
import * as local from '../../frontend/src/services/analyzer.js'

export const mergeChecklist = local.mergeChecklist

// Empty when Flask serves the page. GitHub Pages sets it in docs/config.js.
const API = (window.BRIEFREADY_API || '').trim().replace(/\/+$/, '')
const notSet = !API && window.location.hostname.endsWith('.github.io')
if (!notSet) fetch(API + '/api/health').catch(() => {}) // wakes a sleeping server

const post = async (url, body) => {
  if (notSet) throw new Error('The server address is not set in docs/config.js.')
  const res = await fetch(API + url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(data.error || `Server error ${res.status}`)
  return data
}

export async function analyze(project) {
  try {
    const { analysis, warning } = await post('/api/ui/analyze', { project })
    if (warning) window.alert(warning)
    return analysis
  } catch (error) {
    window.alert(`AI is not available: ${error.message}\nShowing the basic offline analysis instead.`)
    return local.analyze(project)
  }
}

export function buildBrief(p) {
  if (!p.analysis.aiBrief) return local.buildBrief(p)
  const items = (p.checklist || []).filter((i) => i.group !== 'To be confirmed' && i.text)
  return [
    `PROJECT BRIEF: ${p.name}`,
    p.client ? `Client: ${p.client}` : null,
    `\n${p.analysis.aiBrief}`,
    items.length ? `\nDELIVERABLES CHECKLIST\n${items.map((i) => '• ' + i.text + (i.done ? ' (done)' : '')).join('\n')}` : null,
  ].filter(Boolean).join('\n')
}

// Copy every change the frontend saves in the browser into the database.
const KEY = 'briefready.v1'
const original = Storage.prototype.setItem
const sent = new Map()
let timer, latest

async function sync() {
  const projects = JSON.parse(latest).projects || []
  const changed = projects.filter((p) => sent.get(p.id) !== JSON.stringify(p))
  const ids = new Set(projects.map((p) => p.id))
  const deleted = [...sent.keys()].filter((id) => !ids.has(id))
  if (!changed.length && !deleted.length) return
  try {
    await post('/api/ui/sync', { projects: changed, deleted })
    changed.forEach((p) => sent.set(p.id, JSON.stringify(p)))
    deleted.forEach((id) => sent.delete(id))
  } catch (error) { console.warn('Database sync failed:', error.message) }
}

Storage.prototype.setItem = function (key, value) {
  original.call(this, key, value)
  if (key !== KEY || this !== window.localStorage) return
  latest = value
  clearTimeout(timer)
  timer = setTimeout(sync, 800)
}
