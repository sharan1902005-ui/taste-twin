import type { Recommendation } from '../types'
import { ExplanationCard } from './ExplanationCard'

export function RecommendationCard({ recommendation }: { recommendation: Recommendation }) {
  return (
    <article className="recommendation-card">
      <div className="card-header">
        <div>
          <p className="terminal-label">Recommendation</p>
          <h3>{recommendation.title}</h3>
        </div>
        <div className="match-orb">{recommendation.match}%</div>
      </div>
      <p className="muted">Recommended by {recommendation.reason.similar_users} similar users</p>
      <ExplanationCard recommendation={recommendation} />
    </article>
  )
}
