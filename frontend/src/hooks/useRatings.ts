import { useEffect, useState } from 'react'
import type { RatingInput } from '../types'

const STORAGE_KEY = 'taste-twin-ratings'

export function useRatings() {
  const [ratings, setRatings] = useState<RatingInput[]>(() => {
    const saved = localStorage.getItem(STORAGE_KEY)
    return saved ? JSON.parse(saved) : []
  })

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(ratings))
  }, [ratings])

  function rateAnime(rating: RatingInput) {
    setRatings((current) => {
      const withoutExisting = current.filter((item) => item.anime_id !== rating.anime_id)
      return [{ ...rating }, ...withoutExisting]
    })
  }

  function removeRating(animeId: number) {
    setRatings((current) => current.filter((item) => item.anime_id !== animeId))
  }

  return { ratings, rateAnime, removeRating }
}
