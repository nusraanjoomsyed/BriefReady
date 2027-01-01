import React, { useState } from 'react'
import { Empty, go, Icon } from '../ui.jsx'

const date = (t) => new Date(t).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })

function ProjectList({ store, items, onOpen, meta }) {
  return items.map((p) => (
    <div className="line item" key={p.id}>
      <button className="link" onClick={() => onOpen(p)}>
        <b>{p.name}</b><span className="muted">{[p.client, meta(p)].filter(Boolean).join(' · ')}</span>
      </button>
      <button className="icon-btn" aria-label={'Delete ' + p.name} onClick={() => window.confirm(`Delete "${p.name}" and its brief?`) && store.remove(p.id)}><Icon name="trash" size={18} /></button>
    </div>
  ))
}

const openProject = (store) => (p) => { store.open(p.id); go(p.analysis ? '/analysis' : '/new/' + p.id) }
const status = (p) => (p.savedAt ? 'Brief saved' : p.analysis ? 'Analysed' : 'Draft')

export function History({ store }) {
  const [q, setQ] = useState('')
  const saved = store.projects.filter((p) => p.savedAt).sort((a, b) => b.savedAt - a.savedAt)
  if (!saved.length) return <Empty title="Brief history" text="No saved briefs yet. A brief is saved when you copy or download it." />
  return (
    <>
      <h1 className="title glow">Brief history</h1>
      <input placeholder="Search by project name" aria-label="Search briefs" value={q} onChange={(e) => setQ(e.target.value)} />
      <section className="panel">
        <ProjectList store={store} items={saved.filter((p) => p.name.toLowerCase().includes(q.toLowerCase()))}
          onOpen={(p) => { store.open(p.id); go('/brief') }} meta={(p) => date(p.savedAt)} />
      </section>
    </>
  )
}

export function Projects({ store }) {
  if (!store.projects.length) return <Empty title="My projects" text="You have no projects yet." />
  return (
    <>
      <h1 className="title glow">My projects</h1>
      <section className="panel">
        <ProjectList store={store} items={store.projects} onOpen={openProject(store)} meta={status} />
      </section>
    </>
  )
}

export function Dashboard({ store }) {
  const all = store.projects
  const stats = [['Projects', all.length, 'ok'], ['Drafts', all.filter((p) => !p.analysis).length, 'warn'], ['Saved briefs', all.filter((p) => p.savedAt).length, 'bad']]
  return (
    <>
      <h1 className="title glow">Dashboard</h1>
      <div className="stats">{stats.map(([l, n, t]) => <section className={'stat ' + t} key={l}><strong>{n}</strong><h2>{l}</h2></section>)}</div>
      <section className="panel">
        <h2 className="pill">Recent projects</h2>
        {all.length ? <ProjectList store={store} items={all.slice(0, 5)} onOpen={openProject(store)} meta={status} /> : <p className="muted">Nothing yet.</p>}
        <div className="row"><button className="btn primary float" onClick={() => go('/new')}>New project</button></div>
      </section>
    </>
  )
}

export function Settings({ store, toast }) {
  return (
    <>
      <h1 className="title glow">Settings</h1>
      <section className="panel">
        <label className="inline"><input type="checkbox" checked={store.calm} onChange={(e) => store.setCalm(e.target.checked)} /> Reduce motion</label>
        <p className="muted">Your projects are stored only in this browser.</p>
        <div className="row">
          <button className="btn" onClick={() => { if (window.confirm('Delete every project and brief?')) { store.clear(); toast('All data deleted.') } }}>Delete all data</button>
        </div>
      </section>
    </>
  )
}
