import React, { useEffect, useRef, useState } from 'react'
import { useStore } from './store.js'
import { Empty, go, Icon, useToast } from './ui.jsx'
import Landing from './pages/Landing.jsx'
import NewRequest from './pages/NewRequest.jsx'
import { Analysis, Clarifications, Checklist } from './pages/Workspace.jsx'
import Brief from './pages/Brief.jsx'
import { Dashboard, History, Projects, Settings } from './pages/Lists.jsx'

const MENU = [
  ['/', 'home', 'Home'], ['/dashboard', 'grid', 'Dashboard'], ['/new', 'plus', 'New project'], ['/projects', 'folder', 'My projects'],
  ['/analysis', 'pie', 'Analysis'], ['/clarifications', 'help', 'Clarifications'], ['/checklist', 'check', 'Deliverables'],
  ['/brief', 'doc', 'Final brief'], ['/history', 'clock', 'Brief history'], ['/settings', 'gear', 'Settings'],
]

const route = () => window.location.hash.replace(/^#/, '') || '/'

export default function App() {
  const store = useStore()
  const [path, setPath] = useState(route)
  const [menu, setMenu] = useState(false)
  const [msg, toast] = useToast()
  const main = useRef()
  const scrollTo = useRef(null)

  useEffect(() => {
    const on = () => { setPath(route()); setMenu(false) }
    const esc = (e) => e.key === 'Escape' && setMenu(false)
    window.addEventListener('hashchange', on)
    window.addEventListener('keydown', esc)
    return () => { window.removeEventListener('hashchange', on); window.removeEventListener('keydown', esc) }
  }, [])
  useEffect(() => {
    main.current.scrollTop = 0
    if (scrollTo.current) { document.getElementById(scrollTo.current)?.scrollIntoView(); scrollTo.current = null }
  }, [path])

  const [, page = '', arg] = path.split('/')
  const section = (id) => {
    if (path === '/') document.getElementById(id).scrollIntoView({ behavior: store.calm ? 'auto' : 'smooth' })
    else { scrollTo.current = id; go('/') }
  }

  const needsAnalysis = (C) => (store.project?.analysis ? <C store={store} toast={toast} key={store.currentId} /> : <Empty />)
  const views = {
    '': () => <Landing />,
    new: () => <NewRequest store={store} draftId={arg} toast={toast} key={arg || 'new'} />,
    analysis: () => needsAnalysis(Analysis),
    clarifications: () => needsAnalysis(Clarifications),
    checklist: () => needsAnalysis(Checklist),
    brief: () => needsAnalysis(Brief),
    history: () => <History store={store} />,
    projects: () => <Projects store={store} />,
    dashboard: () => <Dashboard store={store} />,
    settings: () => <Settings store={store} toast={toast} />,
  }

  return (
    <div className={'app' + (store.calm ? ' calm' : '')}>
      <div className="frame">
        <header>
          <button className="icon-btn" aria-label="Open menu" aria-expanded={menu} onClick={() => setMenu(true)}><Icon name="menu" size={28} /></button>
          <button className="logo" onClick={() => go('/')}>BriefReady</button>
          <nav aria-label="Main">
            {['Home', 'About', 'Features', 'Contact'].map((n) => (
              <button key={n} className={n === 'Home' && path === '/' ? 'on' : ''} onClick={() => section(n.toLowerCase())}>{n}</button>
            ))}
          </nav>
        </header>
        {store.saveFailed && <p className="error">This browser is blocking storage, so your work will be lost when you close the page.</p>}
        <main ref={main}><div className="page" key={page}>{(views[page] || views[''])()}</div></main>
      </div>

      {menu && <div className="shade" onClick={() => setMenu(false)} />}
      <aside className={'drawer' + (menu ? ' open' : '')} inert={!menu}>
        <div className="line"><span className="logo">BriefReady</span><button className="icon-btn" aria-label="Close menu" onClick={() => setMenu(false)}><Icon name="close" /></button></div>
        {MENU.map(([to, icon, label]) => {
          const on = to === '/' ? path === '/' : path.startsWith(to)
          return <button key={to} className={'menu-item' + (on ? ' on' : '')} onClick={() => { setMenu(false); go(to) }}><Icon name={icon} />{label}</button>
        })}
      </aside>
      <div className={'toast' + (msg ? ' show' : '')} role="status">{msg}</div>
    </div>
  )
}
