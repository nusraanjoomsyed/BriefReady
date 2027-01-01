// Rule-based stand-in for the AI. To connect a real model, replace analyze()
// with a fetch() to your own backend that returns the same shape.
// Never put an AI API key in frontend code.

const TOPICS = [
  { id: 'goal', label: 'Main goal', priority: 'High', q: 'What is the main goal of this project?',
    re: /\b(goal|objective|aim|purpose|so that|in order to|sell|selling|increase|promote|generate leads|book(ing)?s?)\b/i },
  { id: 'audience', label: 'Target audience', priority: 'High', q: 'Who are the target users or customers?',
    re: /\b(audience|users?|customers?|visitors?|students|patients|members|buyers|clients will)\b/i },
  { id: 'features', label: 'Key features', priority: 'High', q: 'Which features are essential for the first release?',
    re: /\b(features?|login|sign[- ]?up|cart|checkout|payments?|search|dashboard|admin|booking|chat|catalog(ue)?|gallery|forms?|notifications?|reports?)\b/i },
  { id: 'budget', label: 'Budget', priority: 'High', q: 'What is the approved budget or budget range?',
    re: /(budget|[₹$€£]\s?\d|\b\d[\d,]*\s?(rupees|inr|usd|dollars|lakhs?)\b|\brs\.?\s?\d)/i },
  { id: 'timeline', label: 'Timeline', priority: 'High', q: 'What is the exact deadline or launch date?',
    re: /\b(deadline|timeline|\d+\s?(days?|weeks?|months?)|january|february|march|april|june|july|august|september|october|november|december|\d{1,2}[/-]\d{1,2}([/-]\d{2,4})?)\b/i },
  { id: 'platform', label: 'Platform', priority: 'Medium', q: 'Which platforms must be supported (web, Android, iOS)?',
    re: /\b(web ?site|web app|mobile|android|ios|iphone|desktop|responsive|browser|app)\b/i },
  { id: 'design', label: 'Design and branding', priority: 'Medium', q: 'Do you have a logo, brand colours or reference designs?',
    re: /\b(logo|brand(ing)?|colou?rs?|theme|design|reference|style guide|mockup|figma)\b/i },
  { id: 'content', label: 'Content', priority: 'Medium', q: 'Who will provide the text, images and other content?',
    re: /\b(content|text|images?|photos?|copywriting|videos?|product details)\b/i },
  { id: 'success', label: 'Success criteria', priority: 'Low', q: 'How will you judge that the project is successful?',
    re: /\b(success|kpi|metric|target|measure|conversion)\b/i },
]

const VAGUE = ['as soon as possible', 'user friendly', 'user-friendly', 'asap', 'modern', 'simple', 'nice', 'good', 'fast',
  'quick', 'soon', 'clean', 'professional', 'attractive', 'beautiful', 'easy', 'better', 'some', 'etc', 'cheap',
  'affordable', 'premium', 'scalable', 'secure', 'seamless', 'intuitive', 'robust']

const split = (t) => t.split(/(?<=[.!?])\s+|\n+|;/).map((s) => s.trim().replace(/^[-•*]\s*/, '')).filter((s) => s.length > 3)
const hasWord = (s, w) => new RegExp(`\\b${w}\\b`, 'i').test(s)

export async function analyze(project) {
  const answers = project.answers || {}
  const answered = Object.values(answers).filter((a) => a.text.trim())
  const given = [project.request, ...(project.extras || [])]
  const sources = [...given, ...answered.map((a) => a.text)]
  const sentences = [...new Set(given.flatMap(split))]
  const all = sources.join('\n')
  const confirmed = [], unclear = [], missing = [], vague = [], questions = []

  const ask = (id, priority, text) => questions.push({ id, priority, text })

  sentences.forEach((s) => {
    const words = VAGUE.filter((w) => hasWord(s, w))
    if (/\b(maybe|might|not sure|tbd|possibly|perhaps)\b|\?/i.test(s)) { unclear.push(s); return }
    if (!words.length) { confirmed.push(s); return }
    const fresh = words.filter((w) => !answers['vague:' + w]?.text.trim())
    if (fresh.length) unclear.push(s)
    else confirmed.push(s)
  })
  answered.forEach((a) => confirmed.push(`${a.question} ${a.text.trim()}`))
  VAGUE.filter((w) => hasWord(given.join('\n'), w)).forEach((w) => {
    const id = 'vague:' + w
    if (!answers[id]?.text.trim()) {
      vague.push(w)
      ask(id, 'Medium', `What exactly do you mean by "${w}"? Please give an example or a measurable target.`)
    }
  })
  TOPICS.forEach((t) => {
    const id = 'topic:' + t.id
    if (t.re.test(all) || answers[id]?.text.trim()) return
    missing.push(t.label)
    ask(id, t.priority, t.q)
  })

  const dependencies = sentences.filter((s) => /\b(depends?|after|once|until|before|requires?|integrat\w*|third[- ]party|gateway|api)\b/i.test(s))
  const conflicts = []
  const both = (a, b, msg) => { if (a.test(all) && b.test(all)) conflicts.push(msg) }
  both(/\b(cheap|low budget|small budget|affordable)\b/i, /\b(premium|advanced|custom|everything)\b/i, 'A low budget is mentioned together with premium or custom work.')
  both(/\b(asap|urgent|\d+ days?|one week|1 week)\b/i, /\b(payment|admin|mobile app|e[- ]?commerce|marketplace)\b/i, 'A very short timeline is combined with large features.')
  both(/\b(no login|without login|no account)\b/i, /\b(user accounts?|sign[- ]?up|order history)\b/i, '"No login" conflicts with account-based features.')
  both(/\bsimple\b/i, /\b(many features|all features|complex|advanced)\b/i, '"Simple" conflicts with a request for complex features.')
  const decisions = sentences.filter((s) => /\b(or|maybe|might|not sure|tbd|later|decide|possibly|perhaps)\b|\?/i.test(s))

  return {
    confirmed, unclear, missing, vague, dependencies, conflicts, decisions, questions,
    deliverables: deliverables(all, missing), analysedAt: Date.now(),
  }
}

function deliverables(all, missing) {
  const out = []
  const add = (group, text) => out.push({ key: `${group}:${text}`, group, text })
  const when = (re, group, text) => { if (re.test(all)) add(group, text) }
  add('Planning', 'Requirements sign-off')
  add('Design', 'Wireframes and user flow')
  add('Design', 'Visual UI design')
  when(/web|site/i, 'Development', 'Responsive website pages')
  when(/\b(android|ios|mobile app)\b/i, 'Development', 'Mobile application')
  when(/e[- ]?commerce|shop|store|sell/i, 'Development', 'Product catalogue, cart and checkout')
  when(/payment|checkout|e[- ]?commerce/i, 'Development', 'Payment gateway integration')
  when(/login|sign[- ]?up|account/i, 'Development', 'User sign-up and login')
  when(/admin|dashboard|manage/i, 'Development', 'Admin dashboard')
  when(/booking|appointment/i, 'Development', 'Booking system')
  when(/search/i, 'Development', 'Search and filters')
  when(/contact|enquiry|inquiry/i, 'Development', 'Contact / enquiry form')
  add('Testing and launch', 'Testing on desktop and mobile')
  add('Testing and launch', 'Deployment and handover')
  missing.forEach((m) => add('To be confirmed', m))
  return out
}

// Keeps the user's edits, ticks, additions and deletions across re-analysis.
export function mergeChecklist(old = [], removed = [], generated) {
  const byKey = new Map(old.filter((i) => i.key).map((i) => [i.key, i]))
  const auto = generated.filter((g) => !removed.includes(g.key))
    .map((g) => byKey.get(g.key) || { ...g, id: g.key, done: false })
  const keys = new Set(generated.map((g) => g.key))
  const kept = old.filter((i) => !i.key || (!keys.has(i.key) && (i.done || i.edited)))
  return [...auto, ...kept]
}

export function buildBrief(p) {
  const a = p.analysis
  const list = (items, empty = 'None identified.') => items.length ? items.map((i) => '• ' + i).join('\n') : empty
  const answers = Object.values(p.answers || {}).filter((x) => x.text.trim()).map((x) => `${x.question} — ${x.text.trim()}`)
  return [
    `PROJECT BRIEF: ${p.name}`,
    p.client ? `Client: ${p.client}` : null,
    `\n1. OVERVIEW\n${p.request.trim()}`,
    p.extras?.length ? `\n2. ADDITIONAL INFORMATION\n${list(p.extras)}` : null,
    `\nCONFIRMED REQUIREMENTS\n${list(a.confirmed)}`,
    `\nCLARIFICATIONS ANSWERED\n${list(answers, 'None yet.')}`,
    `\nDELIVERABLES\n${list((p.checklist || []).filter((i) => i.group !== 'To be confirmed').map((i) => i.text + (i.done ? ' (done)' : '')))}`,
    `\nDEPENDENCIES\n${list(a.dependencies)}`,
    `\nRISKS AND CONFLICTS\n${list(a.conflicts)}`,
    `\nOPEN ITEMS (to be confirmed)\n${list([...a.missing, ...a.unclear, ...a.decisions.filter((d) => !a.unclear.includes(d))])}`,
  ].filter(Boolean).join('\n')
}
