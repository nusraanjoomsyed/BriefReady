import React from 'react'
import { go, Icon } from '../ui.jsx'

export const CONTACT_EMAIL = '' // add your email here

const FEATURES = [
  ['chip', 'AI-Powered', 'Analysis', 'Sorts a raw client message into confirmed, unclear and missing points.'],
  ['edit', 'Clear', 'Requirements', 'Turns vague words into questions you can send to the client.'],
  ['clipboard', 'Organised', 'Deliverables', 'Builds an editable checklist grouped by project stage.'],
  ['shield', 'Professional', 'Output', 'Generates a structured brief to copy or download as PDF.'],
  ['bolt', 'Save Time &', 'Reduce Risk', 'Finds gaps and conflicts before work begins.'],
]

export default function Landing() {
  return (
    <>
      <div className="first" id="home">
      <section className="hero">
        <div>
          <h1>Turn Unclear Ideas<br />Into Clear Project<br />Requirements.</h1>
          <p>BriefReady helps you analyse, clarify and organise your project requirements with the power of AI.</p>
          <div className="row">
            <button className="btn primary big float" onClick={() => go('/new')}>✦&nbsp; Start Your Project</button>
            <button className="btn big float" onClick={() => document.getElementById('features').scrollIntoView({ behavior: 'smooth' })}>Explore Features &nbsp;›</button>
          </div>
        </div>
        <img src="assets/hero.jpg" alt="Project checklist next to an AI chip" />
      </section>

      <section id="features" className="why">
        <h2>Why Choose BriefReady?</h2>
        <div className="cards">
          {FEATURES.map(([icon, a, b, text]) => (
            <article className="card" key={icon} tabIndex="0">
              <Icon name={icon} size={52} />
              <h3>{a}<br />{b}</h3>
              <p>{text}</p>
            </article>
          ))}
        </div>
      </section>

      </div>

      <section id="about" className="panel">
        <h2>About</h2>
        <p>BriefReady takes a client request exactly as it was written, shows what is clear and what is not, and helps you turn it into a brief both sides can agree on.</p>
      </section>
      <section id="contact" className="panel">
        <h2>Contact</h2>
        <p>{CONTACT_EMAIL ? <a href={'mailto:' + CONTACT_EMAIL}>{CONTACT_EMAIL}</a> : 'Contact details coming soon.'}</p>
      </section>
    </>
  )
}
