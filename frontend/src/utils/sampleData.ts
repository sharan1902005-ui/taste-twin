import type { AnimeSearchItem, Recommendation, TasteMapPoint, TasteTwin } from '../types'

export const animeCatalog: AnimeSearchItem[] = [
  { anime_id: 11, title: 'Death Note', genres: ['Psychological', 'Thriller', 'Supernatural'], poster: 'https://images.unsplash.com/photo-1612036782180-6f0b6cd846fe?auto=format&fit=crop&w=500&q=80' },
  { anime_id: 24, title: 'Steins;Gate', genres: ['Sci-Fi', 'Mystery', 'Drama'], poster: 'https://images.unsplash.com/photo-1518709268805-4e9042af2176?auto=format&fit=crop&w=500&q=80' },
  { anime_id: 65, title: 'Psycho-Pass', genres: ['Action', 'Sci-Fi', 'Psychological'], poster: 'https://images.unsplash.com/photo-1519608487953-e999c86e7455?auto=format&fit=crop&w=500&q=80' },
  { anime_id: 81, title: 'Parasyte', genres: ['Horror', 'Action', 'Psychological'], poster: 'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=500&q=80' },
  { anime_id: 90, title: 'Monster', genres: ['Mystery', 'Psychological', 'Drama'], poster: 'https://images.unsplash.com/photo-1516410529446-2c777cb7366d?auto=format&fit=crop&w=500&q=80' },
  { anime_id: 101, title: 'Vinland Saga', genres: ['Action', 'Adventure', 'Historical'], poster: 'https://images.unsplash.com/photo-1533134486753-c833f0ed4866?auto=format&fit=crop&w=500&q=80' },
]

export const sampleRecommendations: Recommendation[] = [
  {
    anime_id: 19,
    anime_index: 90,
    title: 'Monster',
    score: 0.942,
    match: 94,
    confidence: '94%',
    reason: {
      liked: ['Death Note', 'Code Geass'],
      genres: ['Mystery', 'Psychological'],
      themes: ['Detective'],
      studios: ['Madhouse'],
      similar_users: 3,
      taste_twin: { user_index: 102, rating: 10, similarity: 0.93 },
    },
    confidence_breakdown: {
      overall: 94,
      collaborative: 91,
      content: 96,
      neighbor_support: 95,
    },
    trace: {
      cf_score: 0.91,
      content_score: 0.96,
      popularity_penalty: 0.04,
      hybrid_score: 0.94,
      final_score: 0.9,
      cf_weight: 0.5,
      content_weight: 0.5,
    },
  },
]

export const sampleTasteMap: TasteMapPoint[] = [
  { user_index: 0, user_id: 1001, x: -1.2, y: 0.8, cluster: 0, cluster_label: 'Battle Shounen Fans', favorite_anime: ['Naruto', 'Bleach', 'Jujutsu Kaisen'], average_rating: 8.7 },
  { user_index: 1, user_id: 1002, x: -1.0, y: 1.1, cluster: 0, cluster_label: 'Battle Shounen Fans', favorite_anime: ['One Piece', 'Black Clover'], average_rating: 8.4 },
  { user_index: 2, user_id: 1003, x: 1.6, y: -0.9, cluster: 1, cluster_label: 'Mind Game Fans', favorite_anime: ['Monster', 'Death Note', 'Steins;Gate'], average_rating: 9.1 },
  { user_index: 3, user_id: 1004, x: 1.9, y: -0.7, cluster: 1, cluster_label: 'Mind Game Fans', favorite_anime: ['Code Geass', 'Psycho-Pass'], average_rating: 8.9 },
  { user_index: 4, user_id: 1005, x: 0.2, y: 1.8, cluster: 2, cluster_label: 'Romance Fans', favorite_anime: ['Your Name', 'Toradora'], average_rating: 8.5 },
]

export const sampleTasteTwin: TasteTwin = {
  user: { id: 2 },
  twin: { id: 182, similarity: 91.7, badge: 'Twin Flames' },
  similarity: 91.7,
  compatibility: {
    score: 88.4,
    latent_similarity: 91.7,
    shared_favorites: 72,
    genre_overlap: 83,
    rating_correlation: 86,
  },
  shared_favorites: ['Monster', 'Death Note', 'Vinland Saga'],
  recommended_from_twin: [
    { anime_index: 24, anime_id: 9253, title: 'Steins;Gate', twin_rating: 10 },
    { anime_index: 65, anime_id: 13601, title: 'Psycho-Pass', twin_rating: 9 },
    { anime_index: 81, anime_id: 22535, title: 'Parasyte', twin_rating: 9 },
  ],
  shared_genres: ['Psychological', 'Mystery', 'Sci-Fi'],
  taste_difference: {
    you_like: ['Comedy', 'Sports'],
    twin_likes: ['Historical', 'Mecha'],
  },
}
