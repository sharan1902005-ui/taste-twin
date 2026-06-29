import type { Recommendation } from '../types'
import { ConfidenceBar } from './ConfidenceBar'

export function ExplanationCard({ recommendation }: { recommendation: Recommendation }) {
  return (
    <div className="explanation-card">
      <h4>Why this surfaced</h4>
      <div className="evidence-grid">
        <Evidence title="Because You Liked" items={recommendation.reason.liked} />
        <Evidence title="Shared Genres" items={recommendation.reason.genres} />
        <Evidence title="Shared Themes" items={recommendation.reason.themes} />
      </div>
      <ConfidenceBar label="Collaborative" value={recommendation.confidence_breakdown.collaborative} />
      <ConfidenceBar label="Content" value={recommendation.confidence_breakdown.content} />
      <ConfidenceBar label="Neighbor Support" value={recommendation.confidence_breakdown.neighbor_support} />
    </div>
  )
}

function Evidence({ title, items }: { title: string; items: string[] }) {
  return (
    <div>
      <span>{title}</span>
      <ul>
        {(items.length ? items : ['No direct overlap']).slice(0, 4).map((item) => <li key={item}>{item}</li>)}
      </ul>
    </div>
  )
}
