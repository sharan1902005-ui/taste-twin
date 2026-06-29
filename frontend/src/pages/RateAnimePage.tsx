import { useMemo, useState } from 'react'
import type { RatingInput } from '../types'
import { animeCatalog } from '../utils/sampleData'
import { AnimeCard } from '../components/AnimeCard'
import { RatingCard } from '../components/RatingCard'
import { SearchBar } from '../components/SearchBar'

export function RateAnimePage({ ratings, onRate, onRemove }: { ratings: RatingInput[]; onRate: (rating: RatingInput) => void; onRemove: (animeId: number) => void }) {
  const [query, setQuery] = useState('')
  const filtered = useMemo(() => {
    const search = query.toLowerCase()
    return animeCatalog.filter((anime) => `${anime.title} ${anime.genres.join(' ')}`.toLowerCase().includes(search))
  }, [query])

  return (
    <section className="page-grid page-enter">
      <div>
        <p className="terminal-label">Rate Anime</p>
        <h1>Teach the engine what you actually like</h1>
        <SearchBar value={query} onChange={setQuery} />
        <div className="anime-grid">{filtered.map((anime) => <AnimeCard key={anime.anime_id} anime={anime} rating={ratings.find((item) => item.anime_id === anime.anime_id)?.rating ?? 8} onRate={(rating) => onRate({ ...anime, rating })} />)}</div>
      </div>
      <aside className="side-panel">
        <h3>Recent Ratings</h3>
        {ratings.length ? ratings.map((rating) => <RatingCard key={rating.anime_id} rating={rating} onRemove={() => onRemove(rating.anime_id)} />) : <p className="empty-state">Start by rating at least 3 anime.</p>}
      </aside>
    </section>
  )
}
