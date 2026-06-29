import type { Recommendation } from './index'

export type FeedbackType = 'loved' | 'not_interested' | 'watched'

export type RecommendationFeedback = {
  anime_index: number
  feedback: FeedbackType
  updated_at: string
}

export type TimelineEntry = {
  id: string
  created_at: string
  recommendation: Recommendation
  feedback?: FeedbackType
  watch_status?: 'planned' | 'watching' | 'completed' | 'skipped'
}

export type LabWeights = {
  collaborative: number
  content: number
  popularityPenalty: number
  diversity: number
}

export type BenchmarkMetric = {
  model: string
  precision: number
  recall: number
  map: number
  ndcg: number
  latency: number
}
