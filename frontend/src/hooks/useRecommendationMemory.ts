import type { Recommendation } from '../types'
import type { FeedbackType, RecommendationFeedback, TimelineEntry } from '../types/product'
import { usePersistentState } from './usePersistentState'

export function useRecommendationMemory() {
  const [timeline, setTimeline] = usePersistentState<TimelineEntry[]>('taste-twin-timeline', [])
  const [feedback, setFeedback] = usePersistentState<RecommendationFeedback[]>('taste-twin-feedback', [])

  function rememberRecommendations(recommendations: Recommendation[]) {
    const createdAt = new Date().toISOString()
    setTimeline((current) => [
      ...recommendations.map((recommendation) => ({
        id: `${recommendation.anime_index}-${createdAt}`,
        created_at: createdAt,
        recommendation,
      })),
      ...current,
    ].slice(0, 80))
  }

  function saveFeedback(recommendation: Recommendation, value: FeedbackType) {
    const updatedAt = new Date().toISOString()
    setFeedback((current) => [
      { anime_index: recommendation.anime_index, feedback: value, updated_at: updatedAt },
      ...current.filter((item) => item.anime_index !== recommendation.anime_index),
    ])
    setTimeline((current) =>
      current.map((entry) =>
        entry.recommendation.anime_index === recommendation.anime_index
          ? { ...entry, feedback: value }
          : entry,
      ),
    )
  }

  function feedbackBoost(recommendation: Recommendation) {
    const item = feedback.find((entry) => entry.anime_index === recommendation.anime_index)
    if (!item) return 0
    if (item.feedback === 'loved') return 0.05
    if (item.feedback === 'watched') return 0.015
    return -0.08
  }

  function updateWatchStatus(id: string, watch_status: TimelineEntry['watch_status']) {
    setTimeline((current) => current.map((entry) => entry.id === id ? { ...entry, watch_status } : entry))
  }

  return { timeline, feedback, rememberRecommendations, saveFeedback, feedbackBoost, updateWatchStatus }
}
