import type { AnimeSearchItem } from '../types'
import { GenreBadge } from './GenreBadge'
import { Poster } from './Poster'

export function AnimeCard({ anime, rating, onRate }: { anime: AnimeSearchItem; rating: number; onRate: (rating: number) => void }) {
  return (
    <article className="anime-card">
      <Poster src={anime.poster} title={anime.title} />
      <div>
        <h3>{anime.title}</h3>
        <div className="badge-row">{anime.genres.map((genre) => <GenreBadge key={genre}>{genre}</GenreBadge>)}</div>
        <input className="rating-slider" type="range" min="1" max="10" value={rating} onChange={(event) => onRate(Number(event.target.value))} />
        <div className="rating-footer">
          <span>{'★'.repeat(rating)}{'☆'.repeat(10 - rating)}</span>
          <strong>{rating}/10</strong>
        </div>
      </div>
    </article>
  )
}
