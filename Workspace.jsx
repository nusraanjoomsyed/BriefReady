import React, { useState } from 'react'
import { analyze, mergeChecklist, buildBrief } from '../services/analyzer.js'
import { copyText, downloadCSV, downloadPDF } from '../services/export.js'
import { go, Icon } from '../ui.jsx'

// Re-runs the analysis every time; `changes` are applied first.
function useAnalysis(store, toast) {
  const [busy, setBusy] = useState(false)
  const run = async (changes = {}) => {
    const p = { ...store.project, ...changes }
    setBusy(true)
    const analysis = await analyze(p)
    store.patch(p.id, (cur) => ({
      ...changes, analysis, updatedAt: Date.now(),
      checklist: mergeChecklist(cur.checklist, cur.removed, analysis.deliverables),
    }))
    setBusy(false)
    toast('Analysis updated.')
  }
  return [run, busy]
}

function useGenerate(store) {
  const p = store.project
  return () => {
    const text = buildBrief(p)
    if (p.briefEdited && p.brief !== text && !window.confirm('Replace your edited brief with a newly generated one?')) return go('/brief')
    store.patch(p.id, { brief: text, briefEdited: false, ...(p.savedAt ? { savedAt: Date.now() } : {}) })
    go('/brief')
  }
}

export function Actions({ store, here }) {
  const generate = useGenerate(store)
  return (
    <div className="actions">
      {here !== 'analysis' && <button className="btn float" onClick={() => go('/analysis')}>‹ Analysis</button>}
      {here !== 'clarifications' && <button className="btn float" onClick={() => go('/clarifications')}>Clarification questions</button>}
      {here !== 'checklist' && <button className="btn float" onClick={() => go('/checklist')}>Checklist</button>}
      <button className="btn primary float" onClick={generate}>✦ Generate brief</button>
    </div>
  )
}

const Head = ({ p, sub }) => (<><h1 className="title glow">{p.name}</h1><p className="muted">{sub}</p></>)

export function Analysis({ store, toast }) {
  const p = store.project, a = p.analysis
  const [extra, setExtra] = useState('')
  const [run, busy] = useAnalysis(store, toast)
  const update = () => {
    const t = extra.trim()
    run(t ? { extras: [...p.extras, t] } : {})
    setExtra('')
  }
  const stats = [['Confirmed', a.confirmed, 'ok'], ['Unclear', a.unclear, 'warn'], ['Missing', a.missing, 'bad']]
  return (
    <>
      <div className="head-row">
        <div><Head p={p} sub="AI analysis of the client request" /></div>
        <section className="panel req">
          <div className="req-text">
          <h2 className="pill">✦ Requirements</h2>
          <p className="pre">{p.request}</p>
          {p.extras.map((x, i) => (
            <div className="line" key={i}>
              <span>{x}</span>
              <button className="icon-btn" aria-label="Remove requirement" onClick={() => run({ extras: p.extras.filter((_, j) => j !== i) })}><Icon name="trash" size={16} /></button>
            </div>
          ))}
          </div>
          <div className="req-add">
          <label>Add new information or requirements
            <textarea rows="2" value={extra} onChange={(e) => setExtra(e.target.value)} />
          </label>
          <div className="row">
            <button className="btn primary float" onClick={update} disabled={busy}>{busy ? 'Analysing…' : 'Update analysis'}</button>
          </div>
          </div>
        </section>
      </div>
      <div className="stats">
        {stats.map(([label, items, tone]) => (
          <section className={'stat ' + tone} key={label}>
            <strong>{items.length}</strong><h2>{label}</h2>
            <ul>{items.map((i) => <li key={i}>{i}</li>)}</ul>
            {!items.length && <p className="muted">Nothing here</p>}
          </section>
        ))}
      </div>
      <div className="quad">
        {[['Vague terms', a.vague], ['Dependencies', a.dependencies], ['Conflicts', a.conflicts], ['Unresolved decisions', a.decisions]].map(([label, items]) => (
          <section className="panel" key={label}>
            <h2 className="pill">{label}</h2>
            {items.length ? <ul>{items.map((i) => <li key={i}>{i}</li>)}</ul> : <p className="muted">Nothing found</p>}
          </section>
        ))}
      </div>
      <div className="foot end">
        <button className="btn primary big float" aria-label="Go to clarifications" title="Clarifications" onClick={() => go('/clarifications')}>→</button>
      </div>
    </>
  )
}

export function Clarifications({ store, toast }) {
  const p = store.project, a = p.analysis
  const [filter, setFilter] = useState('All')
  const [extra, setExtra] = useState('')
  const [editing, setEditing] = useState(false)
  const [run, busy] = useAnalysis(store, toast)
  const generate = useGenerate(store)
  const done = Object.entries(p.answers).map(([id, x]) => ({ id, priority: x.priority, text: x.question }))
  const all = [...a.questions, ...done.filter((d) => !a.questions.some((q) => q.id === d.id))]
    .map((q) => ({ ...q, text: p.questionEdits?.[q.id] ?? q.text }))
  const shown = all.filter((q) => filter === 'All' || q.priority === filter)
  const rows = () => [['Priority', 'Question'], ...all.map((q) => [q.priority, q.text])]
  const asText = () => all.map((q, i) => `${i + 1}. [${q.priority}] ${q.text}`).join('\n')
  const copy = async (t) => toast((await copyText(t)) ? 'Copied.' : 'Copy failed. Select the text and copy it.')

  const editQuestion = (q, text) => store.patch(p.id, (cur) => ({
    questionEdits: { ...cur.questionEdits, [q.id]: text },
    answers: cur.answers[q.id] ? { ...cur.answers, [q.id]: { ...cur.answers[q.id], question: text } } : cur.answers,
  }))
  const update = () => {
    const t = extra.trim()
    run(t ? { extras: [...p.extras, t] } : {})
    setExtra('')
  }

  const change = (fn) => store.patch(p.id, (cur) => ({ checklist: fn(cur.checklist) }))
  const editItem = (id, c) => change((l) => l.map((i) => (i.id === id ? { ...i, ...c } : i)))
  const addItem = (group) => change((l) => [...l, { id: 'u' + Date.now(), group, text: '', done: false }])
  const removeItem = (item) => store.patch(p.id, (cur) => ({
    checklist: cur.checklist.filter((i) => i.id !== item.id),
    removed: item.key ? [...cur.removed, item.key] : cur.removed,
  }))
  const confirmItems = p.checklist.filter((i) => i.group === 'To be confirmed')
  const checkItems = p.checklist.filter((i) => i.group !== 'To be confirmed')
  const listText = (items) => items.map((i) => `[${i.done ? 'x' : ' '}] ${i.text}`).join('\n')
  const copyAll = () => copy(`${p.name}\n\nClarification questions\n${asText()}\n\nChecklist\n${listText(checkItems)}\n\nTo be confirmed\n${listText(confirmItems)}`)
  const save = () => {
    setEditing(false)
    toast(store.saveFailed ? 'This browser is blocking storage.' : 'Saved.')
  }
  const heading = (title, text) => (
    <div className="line">
      <h2 className="pill">{title}</h2>
      <button className="icon-btn" aria-label={'Copy ' + title} title={'Copy ' + title} onClick={() => copy(text)}><Icon name="copy" size={20} /></button>
    </div>
  )
  const section = (title, items, newGroup) => (
    <section className="panel">
      {heading(title, listText(items))}
      {items.map((i) => (
        <div className="check" key={i.id}>
          <input type="checkbox" checked={i.done} onChange={(e) => editItem(i.id, { done: e.target.checked })} aria-label={'Done: ' + i.text} />
          {editing ? (
            <>
              <input value={i.text} onChange={(e) => editItem(i.id, { text: e.target.value, edited: true })} aria-label={title + ' item'} placeholder="Describe the item" />
              <button className="icon-btn" aria-label="Delete item" onClick={() => removeItem(i)}><Icon name="trash" size={18} /></button>
            </>
          ) : <span>{i.text}</span>}
        </div>
      ))}
      {!items.length && <p className="muted">Nothing here</p>}
      {editing && <button className="btn small" onClick={() => addItem(newGroup)}>+ Add item</button>}
    </section>
  )

  return (
    <>
      <h1 className="title glow">{p.name}</h1>
      <div className="row end">
        <button className={'btn' + (editing ? ' primary' : '')} aria-pressed={editing} onClick={() => setEditing(true)}>Edit</button>
        <button className="btn" onClick={save}>Save</button>
        <button className="btn primary" onClick={copyAll}>Copy</button>
      </div>
      <div className="clar">
        <section className="panel">
          {heading('Clarification questions', asText())}
          <div className="row">
            {['All', 'High', 'Medium', 'Low'].map((f) => (
              <button key={f} className={'btn small' + (filter === f ? ' primary' : '')} aria-pressed={filter === f} onClick={() => setFilter(f)}>{f}</button>
            ))}
          </div>
          <ol className="qlist">
            {shown.map((q) => (
              <li key={q.id}>
                <div className="line">
                  {editing
                    ? <input aria-label="Question" value={q.text} onChange={(e) => editQuestion(q, e.target.value)} />
                    : <span>{q.text}</span>}
                  <em className={'tag ' + q.priority}>{q.priority}</em>
                  <button className="icon-btn" aria-label="Copy question" onClick={() => copy(q.text)}><Icon name="copy" size={16} /></button>
                </div>
              </li>
            ))}
          </ol>
          {!shown.length && <p className="muted">No questions in this list.</p>}
          <label>Add new information or requirements
            <textarea rows="3" value={extra} onChange={(e) => setExtra(e.target.value)} />
          </label>
          <div className="row">
            <button className="btn primary float" onClick={update} disabled={busy}>{busy ? 'Analysing…' : 'Update analysis'}</button>
            <button className="btn" onClick={() => downloadPDF(p.name + ' questions', asText() || 'No questions.')}>Export PDF</button>
            <button className="btn" onClick={() => downloadCSV(p.name + ' questions', rows())}>Export for Excel</button>
          </div>
        </section>
        <div className="side">
          {section('Checklist', checkItems, 'My items')}
          {section('To be confirmed', confirmItems, 'To be confirmed')}
        </div>
      </div>
      <div className="foot">
        <button className="btn primary big float" aria-label="Back to analysis" title="Analysis" onClick={() => go('/analysis')}>←</button>
        <button className="btn primary big float" onClick={generate}>✦ Generate brief</button>
      </div>
    </>
  )
}

export function Checklist({ store, toast }) {
  const p = store.project
  const items = p.checklist
  const pct = items.length ? Math.round((items.filter((i) => i.done).length / items.length) * 100) : 0
  const groups = [...new Set(items.map((i) => i.group))]
  const change = (fn) => store.patch(p.id, (cur) => ({ checklist: fn(cur.checklist) }))
  const edit = (id, c) => change((l) => l.map((i) => (i.id === id ? { ...i, ...c } : i)))
  const add = (group = 'My items') => change((l) => [...l, { id: 'u' + Date.now(), group, text: '', done: false }])
  const remove = (item) => store.patch(p.id, (cur) => ({
    checklist: cur.checklist.filter((i) => i.id !== item.id),
    removed: item.key ? [...cur.removed, item.key] : cur.removed,
  }))
  const asText = () => groups.map((g) => g + '\n' + items.filter((i) => i.group === g).map((i) => `[${i.done ? 'x' : ' '}] ${i.text}`).join('\n')).join('\n\n')

  return (
    <>
      <Head p={p} sub="Deliverables checklist. Click any item to edit it." />
      <section className="panel">
        <b>{pct}% complete</b>
        <progress max="100" value={pct} />
        <div className="row">
          <button className="btn" onClick={() => add()}>Add item</button>
          <button className="btn primary float" onClick={() => toast(store.saveFailed ? 'This browser is blocking storage.' : 'Checklist saved.')}>Save checklist</button>
          <button className="btn" onClick={async () => toast((await copyText(asText())) ? 'Copied.' : 'Copy failed.')}>Copy</button>
          <button className="btn" onClick={() => downloadPDF(p.name + ' checklist', asText() || 'Empty checklist.')}>Export PDF</button>
          <button className="btn" onClick={() => downloadCSV(p.name + ' checklist', [['Group', 'Item', 'Done'], ...items.map((i) => [i.group, i.text, i.done ? 'Yes' : 'No'])])}>Export for Excel</button>
        </div>
      </section>
      {groups.map((g) => (
        <section className="panel" key={g}>
          <h2 className="pill">{g}</h2>
          {items.filter((i) => i.group === g).map((i) => (
            <div className="check" key={i.id}>
              <input type="checkbox" checked={i.done} onChange={(e) => edit(i.id, { done: e.target.checked })} aria-label={'Done: ' + i.text} />
              <input value={i.text} onChange={(e) => edit(i.id, { text: e.target.value, edited: true })} aria-label="Checklist item" placeholder="Describe the item" />
              <button className="icon-btn" aria-label="Delete item" onClick={() => remove(i)}><Icon name="trash" size={18} /></button>
            </div>
          ))}
          <button className="btn small" onClick={() => add(g)}>+ Add to {g}</button>
        </section>
      ))}
      <Actions store={store} here="checklist" />
    </>
  )
}
