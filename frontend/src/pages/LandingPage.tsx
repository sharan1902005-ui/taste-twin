import { Link } from 'react-router-dom'
import { ArrowRight, Brain, GitBranch, Map, Radar } from 'lucide-react'

export function LandingPage() {
  return (
    <section className="landing page-enter">
      <div className="hero-panel">
        <p className="terminal-label">Anime Discovery Terminal</p>
        <h1>Taste Twin</h1>
        <h2>Discover your anime DNA</h2>
        <p>Rate anime, explore your Taste Universe, find your anime soulmate, and get explainable recommendations powered by hybrid AI.</p>
        <Link className="primary-cta" to="/rate">Get Started <ArrowRight size={18} /></Link>
      </div>
      <div className="feature-grid">
        <Feature icon={Brain} title="Explainable AI" text="Every recommendation includes evidence you can inspect." />
        <Feature icon={Map} title="Taste Universe" text="A galaxy of users clustered by anime taste." />
        <Feature icon={GitBranch} title="Taste Twin" text="Find the profile that matches your anime DNA." />
        <Feature icon={Radar} title="Hybrid Engine" text="SVD signals fused with semantic content similarity." />
      </div>
      <div className="stats-row"><strong>17K+<span>Anime</span></strong><strong>10K+<span>Users</span></strong><strong>500K+<span>Ratings</span></strong></div>
    </section>
  )
}

function Feature({ icon: Icon, title, text }: { icon: typeof Brain; title: string; text: string }) {
  return <article className="glass-card"><Icon size={22} /><h3>{title}</h3><p>{text}</p></article>
}
