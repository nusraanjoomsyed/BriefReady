import React, { useState } from 'react'
import { analyze, mergeChecklist } from '../services/analyzer.js'
import { go } from '../ui.jsx'

const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7)

export default function NewRequest({ store, draftId, toast }) {
  const draft = store.projects.find((p) => p.id === draftId)
  const [f, setF] = useState({ name: draft?.name || '', client: draft?.client || '', request: draft?.request || '' })
  const [file, setFile] = useState('')
  const [errors, setErrors] = useState({})
  const [busy, setBusy] = useState(false)
  const set = (k) => (e) => { setF({ ...f, [k]: e.target.value }); setErrors({ ...errors, [k]: '' }) }

  async function readFile(fl) {
    if (!fl) return
    if (fl.size > 1_000_000) return toast('Please choose a file under 1 MB.')
    try {
      const text = await fl.text()
      let next = { request: text }
      if (/\.json$/i.test(fl.name)) {
        const j = JSON.parse(text)
        next = { name: j.projectName || j.name, client: j.clientName || j.client, request: j.request || j.message }
        if (typeof next.request !== 'string') return toast('The JSON file needs a "request" text field.')
      }
      setF((old) => ({
        name: String(next.name || old.name), client: String(next.client || old.client), request: next.request,
      }))
      setFile(fl.name); setErrors({})
    } catch { toast('Could not read that file.') }
  }

  const build = () => ({
    extras: [], answers: {}, checklist: [], removed: [], ...draft,
    id: draft?.id || newId(), name: f.name.trim(), client: f.client.trim(), request: f.request.trim(), updatedAt: Date.now(),
  })

  async function submit(e) {
    e.preventDefault()
    const er = {}
    if (!f.name.trim()) er.name = 'Project name is required.'
    if (!f.request.trim()) er.request = 'Client request message is required.'
    setErrors(er)
    if (er.name || er.request) return document.getElementById(er.name ? 'name' : 'request').focus()
    setBusy(true)
    const p = build()
    const analysis = await analyze(p)
    store.upsert({ ...p, analysis, checklist: mergeChecklist(p.checklist, p.removed, analysis.deliverables) })
    go('/analysis')
  }

  function saveDraft() {
    if (!f.name.trim()) return setErrors({ name: 'Add a project name to save a draft.' })
    const p = build()
    store.upsert(p)
    toast('Draft saved in My projects.')
    go('/new/' + p.id)
  }

  return (
    <form onSubmit={submit} noValidate>
      <h1 className="title">New request</h1>
      <p className="muted">Paste the request as the client wrote it. Fields marked <b className="star">*</b> are required.</p>
      <div className="fields">
        <label><span>Project name <b className="star">*</b></span>
          <input id="name" value={f.name} onChange={set('name')} placeholder="Project name" required aria-invalid={!!errors.name} maxLength="120" />
          {errors.name && <span className="error" role="alert">{errors.name}</span>}
        </label>
        <label><span>Client name <span className="muted">(optional)</span></span>
          <input value={f.client} onChange={set('client')} placeholder="Client name" maxLength="120" />
        </label>
        <label className="drop" onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); readFile(e.dataTransfer.files[0]) }}>
          <span>Drag a JSON or text file here or browse (optional)</span>
          <input type="file" accept=".json,.txt" onChange={(e) => readFile(e.target.files[0])} />
          {file && <span className="muted">Loaded: {file}</span>}
        </label>
      </div>
      <label><span>Client request message <b className="star">*</b></span>
        <textarea id="request" rows="8" value={f.request} onChange={set('request')} placeholder="We need a modern, simple website ASAP..." required aria-invalid={!!errors.request} />
        {errors.request && <span className="error" role="alert">{errors.request}</span>}
      </label>
      <div className="row">
        <button className="btn primary big float" disabled={busy}>{busy ? 'Analysing…' : 'Analyse request'}</button>
        <button type="button" className="btn big" onClick={saveDraft}>Save as draft</button>
      </div>
    </form>
  )
}
