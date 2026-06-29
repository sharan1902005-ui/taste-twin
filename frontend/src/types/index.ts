export type RatingInput = {
  anime_id: number
  title: string
  rating: number
  genres: string[]
  poster: string
}

export type AnimeSearchItem = {
  anime_id: number
  title: string
  genres: string[]
  poster: string
}

export type Recommendation = {
  anime_id: number | null
  anime_index: number
  title: string
  score: number
  match: number
  confidence: string
  reason: {
    liked: string[]
    genres: string[]
    themes: string[]
    studios: string[]
    similar_users: number
    taste_twin?: {
      user_index: number
      rating: number
      similarity: number
    }
  }
  confidence_breakdown: {
    overall: number
    collaborative: number
    content: number
    neighbor_support: number
  }
  trace: {
    cf_score: number
    content_score: number
    popularity_penalty: number
    hybrid_score: number
    final_score: number
    cf_weight: number
    content_weight: number
  }
}

export type TasteMapPoint = {
  user_index: number
  user_id: number
  x: number
  y: number
  cluster: number
  cluster_label: string
  favorite_anime: string[]
  average_rating: number
}

export type TasteTwin = {
  user: { id: number }
  twin: {
    id: number
    similarity: number
    badge: string
  }
  similarity: number
  compatibility: {
    score: number
    latent_similarity: number
    shared_favorites: number
    genre_overlap: number
    rating_correlation: number
  }
  shared_favorites: string[]
  recommended_from_twin: {
    anime_index: number
    anime_id: number | null
    title: string
    twin_rating: number
  }[]
  shared_genres: string[]
  taste_difference: {
    you_like: string[]
    twin_likes: string[]
  }
}

export type HealthStatus = {
  status: string
  model_loaded: boolean
  loaded_components: Record<string, boolean>
}
