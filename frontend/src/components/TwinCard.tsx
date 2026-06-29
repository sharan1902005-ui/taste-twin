import type { TasteTwin } from '../types'
import { ConfidenceBar } from './ConfidenceBar'

export function TwinCard({ twin }: { twin: TasteTwin }) {
  return (
    <article className="twin-card">
      <div className="twin-headline">
        <div>
          <span>YOU</span>
          <strong>{twin.compatibility.score}%</strong>
        </div>
        <div>
          <span>TASTE TWIN</span>
          <strong>User {twin.twin.id}</strong>
        </div>
      </div>
      <p className="badge-glow">{twin.twin.badge}</p>
      <Panel title="Shared Favorites" items={twin.shared_favorites} />
      <Panel title="Twin Recommends" items={twin.recommended_from_twin.map((item) => `${item.title} (${item.twin_rating}/10)`)} />
      <Panel title="Shared Genres" items={twin.shared_genres} />
      <ConfidenceBar label="Latent" value={twin.compatibility.latent_similarity} />
      <ConfidenceBar label="Favorites" value={twin.compatibility.shared_favorites} />
      <ConfidenceBar label="Genres" value={twin.compatibility.genre_overlap} />
    </article>
  )
}

function Panel({ title, items }: { title: string; items: string[] }) {
  return (
    <section className="mini-panel">
      <h4>{title}</h4>
      <div className="pill-list">{(items.length ? items : ['Not enough evidence']).slice(0, 6).map((item) => <span key={item}>{item}</span>)}</div>
    </section>
  )
}
