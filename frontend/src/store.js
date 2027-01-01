import { useEffect, useState } from 'react'

const KEY = 'briefready.v1'
const empty = { projects: [], currentId: null, calm: false }

function load() {
  try {
    const d = JSON.parse(localStorage.getItem(KEY))
    return d && Array.isArray(d.projects) ? { ...empty, ...d } : empty
  } catch { return empty }
}

export function useStore() {
  const [data, setData] = useState(load)
  const [saveFailed, setSaveFailed] = useState(false)
  useEffect(() => {
    try { localStorage.setItem(KEY, JSON.stringify(data)); setSaveFailed(false) } catch { setSaveFailed(true) }
  }, [data])

  return {
    ...data,
    saveFailed,
    project: data.projects.find((p) => p.id === data.currentId) || null,
    upsert: (p) => setData((d) => ({
      ...d, currentId: p.id,
      projects: d.projects.some((x) => x.id === p.id) ? d.projects.map((x) => (x.id === p.id ? p : x)) : [p, ...d.projects],
    })),
    patch: (id, changes) => setData((d) => ({
      ...d, projects: d.projects.map((p) => (p.id === id ? { ...p, ...(typeof changes === 'function' ? changes(p) : changes) } : p)),
    })),
    open: (id) => setData((d) => ({ ...d, currentId: id })),
    remove: (id) => setData((d) => ({ ...d, projects: d.projects.filter((p) => p.id !== id), currentId: d.currentId === id ? null : d.currentId })),
    setCalm: (calm) => setData((d) => ({ ...d, calm })),
    clear: () => setData(empty),
  }
}
