import axios from 'axios'
import type { HealthStatus, Recommendation, TasteMapPoint, TasteTwin } from '../types'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api/v1',
  timeout: 15000,
})

export async function health() {
  const response = await api.get<HealthStatus>('/health')
  return response.data
}

export async function recommend(ratings: { anime_id: number; rating: number }[], top_n = 10) {
  const response = await api.post<Recommendation[]>('/recommend', { ratings, top_n })
  return response.data
}

export async function tasteMap(limit = 2500) {
  const response = await api.get<TasteMapPoint[]>('/taste-map', { params: { limit } })
  return response.data
}

export async function nearbyUsers(userIndex: number, n = 6) {
  const response = await api.get<TasteMapPoint[]>(`/nearby-users/${userIndex}`, { params: { n } })
  return response.data
}

export async function tasteTwin(userIndex: number) {
  const response = await api.get<TasteTwin>(`/taste-twin/${userIndex}`)
  return response.data
}
