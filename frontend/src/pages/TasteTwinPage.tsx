import { useState } from 'react'
import { tasteTwin } from '../services/api'
import { sampleTasteTwin } from '../utils/sampleData'
import type { TasteTwin } from '../types'
import { TwinCard } from '../components/TwinCard'

export function TasteTwinPage() {
  const [userIndex, setUserIndex] = useState(2)
  const [twin, setTwin] = useState<TasteTwin>(sampleTasteTwin)
  const [error, setError] = useState('')

  async function compare() {
    try {
      setError('')
      setTwin(await tasteTwin(userIndex))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Couldn't load Taste Twin.")
    }
  }

  return (
    <section className="page-grid page-enter">
      <div>
        <p className="terminal-label">Compare</p>
        <h1>Your anime soulmate protocol</h1>
        <div className="control-row"><input type="number" value={userIndex} onChange={(event) => setUserIndex(Number(event.target.value))} /><button className="primary-cta" onClick={compare}>Compare Twin</button></div>
        {error ? <div className="error-card">{error}</div> : null}
      </div>
      <TwinCard twin={twin} />
    </section>
  )
}
