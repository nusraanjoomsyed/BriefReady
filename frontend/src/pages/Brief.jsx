import React from 'react'
import { copyText, downloadPDF } from '../services/export.js'
import { Empty, go } from '../ui.jsx'

export default function Brief({ store, toast }) {
  const p = store.project
  if (!p.brief) {
    return <Empty title="No brief yet" text="Open the analysis and click Generate brief." />
  }
  const save = () => store.patch(p.id, { savedAt: Date.now() })
  async function copy() {
    if (!(await copyText(p.brief))) return toast('Copy failed. Select the text and copy it.')
    save()
    toast('Copied and saved in Brief history.')
  }
  function pdf() {
    downloadPDF(p.name + ' brief', p.brief)
    save()
    toast('PDF downloaded and brief saved in history.')
  }
  return (
    <>
      <h1 className="title glow">{p.name}</h1>
      <p className="muted">{p.savedAt ? 'Saved in Brief history. Edits are saved automatically.' : 'Copy or download this brief to save it in Brief history. You can edit the text.'}</p>
      <section className="panel">
        <textarea className="brief" aria-label="Project brief" value={p.brief}
          onChange={(e) => store.patch(p.id, { brief: e.target.value, briefEdited: true })} />
        <div className="row">
          <button className="btn primary float" onClick={copy}>Copy</button>
          <button className="btn primary float" onClick={pdf}>Download as PDF</button>
          <button className="btn" onClick={() => go('/analysis')}>‹ Back to analysis</button>
          <button className="btn" onClick={() => go('/history')}>Brief history</button>
        </div>
      </section>
    </>
  )
}
