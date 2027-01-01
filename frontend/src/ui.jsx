import React, { useEffect, useRef, useState } from 'react'

export const go = (path) => { window.location.hash = path }

const PATHS = {
  home: 'M3 11 12 4l9 7M5 10v10h5v-6h4v6h5V10',
  grid: 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
  plus: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 8v8M8 12h8',
  folder: 'M4 7h16v13H4zM9 7V4h6v3M9 12h6M12 12v4',
  pie: 'M12 3a9 9 0 1 0 9 9h-9z',
  help: 'M8.5 9a3.5 3.5 0 1 1 5 3.2c-1 .5-1.5 1.2-1.5 2.3M12 18.5v.5',
  check: 'M4 4h16v16H4zM8 12l3 3 5-6',
  doc: 'M6 3h9l4 4v14H6zM9 12h7M9 16h7',
  clock: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l4 2',
  gear: 'M12 8.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7zM12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2',
  menu: 'M4 6h16M4 12h16M4 18h16',
  close: 'M6 6l12 12M18 6 6 18',
  chip: 'M6 6h12v12H6zM9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4M9 15l2-6 2 6M9.7 13h2.6M15.5 9v6',
  edit: 'M19 13v7H4V5h7M9 15l1-4 8-8 3 3-8 8z',
  clipboard: 'M8 4H5v17h14V4h-3M8 2h8v4H8zM8.5 13l2.5 2.5 4.500-5',
  shield: 'M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM8.500 12l2.500 2.500 4.500-5',
  bolt: 'M13 2 5 14h6l-1 8 9-13h-6z',
  copy: 'M9 9h11v11H9zM5 15H4V4h11v1',
  trash: 'M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13',
}

export const Icon = ({ name, size = 20 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.800" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={PATHS[name]} /></svg>
)

export function useToast() {
  const [msg, setMsg] = useState('')
  const timer = useRef()
  useEffect(() => () => clearTimeout(timer.current), [])
  const toast = (m) => { setMsg(m); clearTimeout(timer.current); timer.current = setTimeout(() => setMsg(''), 2600) }
  return [msg, toast]
}

export const Empty = ({ title = 'No project open', text = 'Start a new project or open one from My projects.' }) => (
  <section className="panel">
    <h2>{title}</h2>
    <p className="muted">{text}</p>
    <div className="row">
      <button className="btn primary" onClick={() => go('/new')}>New project</button>
      <button className="btn" onClick={() => go('/projects')}>My projects</button>
    </div>
  </section>
)
