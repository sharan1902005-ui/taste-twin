import { useState } from 'react'
import type { RatingInput, Recommendation } from '../types'
import { recommend } from '../services/api'
import { sampleRecommendations } from '../utils/sampleData'
import { LoadingSkeleton } from '../components/LoadingSkeleton'
import { RecommendationCard } from '../components/RecommendationCard'

export function RecommendationsPage({ ratings }: { ratings: RatingInput[] }) {
  const [items, setItems] = useState<Recommendation[]>(sampleRecommendations)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  async function loadRecommendations() {
    setIsLoading(true)
    setError('')
    try {
      const data = await recommend(ratings.map(({ anime_id, rating }) => ({ anime_id, rating })))
      setItems(data)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Couldn't load recommendations.")
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <section className="page-enter">
      <div className="section-heading"><p className="terminal-label">Discover</p><h1>Explainable recommendations</h1><button className="primary-cta" onClick={loadRecommendations} disabled={ratings.length < 1}>Get Recommendations</button></div>
      {ratings.length < 1 ? <div className="empty-state">Start by rating at least 3 anime.</div> : null}
      {error ? <div className="error-card">{error}<button onClick={loadRecommendations}>Retry</button></div> : null}
      {isLoading ? <LoadingSkeleton count={3} /> : <div className="recommendation-grid">{items.map((item) => <RecommendationCard key={`${item.anime_index}-${item.title}`} recommendation={item} />)}</div>}
    </section>
  )
}
