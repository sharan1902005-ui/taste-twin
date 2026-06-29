import { X } from 'lucide-react'
import type { RatingInput } from '../types'

export function RatingCard({ rating, onRemove }: { rating: RatingInput; onRemove: () => void }) {
  return (
    <div className="rating-chip">
      <span>{rating.title}</span>
      <strong>{rating.rating}/10</strong>
      <button type="button" onClick={onRemove} aria-label={`Remove ${rating.title}`}>
        <X size={14} />
      </button>
    </div>
  )
}
