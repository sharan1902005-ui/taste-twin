import { useState } from 'react'
import { nearbyUsers, tasteMap } from '../services/api'
import type { TasteMapPoint } from '../types'
import { sampleTasteMap } from '../utils/sampleData'
import { TasteMap } from '../components/TasteMap'

export function TasteUniversePage() {
  const [points, setPoints] = useState<TasteMapPoint[]>(sampleTasteMap)
  const [selected, setSelected] = useState<TasteMapPoint>(sampleTasteMap[2])
  const [nearby, setNearby] = useState<TasteMapPoint[]>([])
  const [error, setError] = useState('')

  async function loadMap() {
    try {
      const data = await tasteMap()
      setPoints(data)
      if (data[0]) setSelected(data[0])
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Couldn't load Taste Universe.")
    }
  }

  async function selectUser(userIndex: number) {
    const user = points.find((point) => point.user_index === userIndex)
    if (user) setSelected(user)
    try {
      setNearby(await nearbyUsers(userIndex))
    } catch {
      setNearby([])
    }
  }

  return (
    <section className="page-enter">
      <div className="section-heading"><p className="terminal-label">Galaxy Mode</p><h1>Anime Taste Universe</h1><button className="primary-cta" onClick={loadMap}>Load Map</button></div>
      {error ? <div className="error-card">{error}</div> : null}
      <div className="universe-layout"><TasteMap points={points} selected={selected} onSelect={selectUser} /><aside className="side-panel"><h3>{selected.cluster_label}</h3><p>User {selected.user_index}</p><h4>Top Anime</h4>{selected.favorite_anime.map((item) => <span className="data-pill" key={item}>{item}</span>)}<h4>Nearby Profiles</h4>{(nearby.length ? nearby : sampleTasteMap).slice(0, 4).map((user) => <button className="nearby-button" key={user.user_index} onClick={() => selectUser(user.user_index)}>User {user.user_index}<span>{user.cluster_label}</span></button>)}</aside></div>
    </section>
  )
}
