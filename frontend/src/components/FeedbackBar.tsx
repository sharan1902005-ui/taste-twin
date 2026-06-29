import { CheckCircle2, Eye, ThumbsDown, ThumbsUp } from 'lucide-react'
import type { Recommendation } from '../types'
import type { FeedbackType } from '../types/product'

export function FeedbackBar({ recommendation, onFeedback }: { recommendation: Recommendation; onFeedback: (recommendation: Recommendation, feedback: FeedbackType) => void }) {
  return (
    <div className="feedback-bar">
      <button type="button" onClick={() => onFeedback(recommendation, 'loved')}><ThumbsUp size={16} />Loved It</button>
      <button type="button" onClick={() => onFeedback(recommendation, 'not_interested')}><ThumbsDown size={16} />Not Interested</button>
      <button type="button" onClick={() => onFeedback(recommendation, 'watched')}><Eye size={16} />Already Watched</button>
      <span><CheckCircle2 size={15} />Feedback tunes future rankings locally</span>
    </div>
  )
}
