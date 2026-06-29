import { Background, Controls, MiniMap, ReactFlow, type Edge, type Node } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import type { Recommendation } from '../types'

export function ExplainabilityGraph({ recommendation }: { recommendation: Recommendation }) {
  const nodes: Node[] = [
    { id: 'rec', position: { x: 360, y: 20 }, data: { label: recommendation.title }, type: 'input' },
    { id: 'score', position: { x: 370, y: 340 }, data: { label: `Hybrid ${recommendation.trace.hybrid_score.toFixed(2)}` }, type: 'output' },
    ...recommendation.reason.liked.slice(0, 3).map((title, index) => ({
      id: `liked-${index}`,
      position: { x: 40, y: 100 + index * 86 },
      data: { label: title },
    })),
    ...recommendation.reason.genres.slice(0, 3).map((genre, index) => ({
      id: `genre-${index}`,
      position: { x: 360, y: 110 + index * 76 },
      data: { label: genre },
    })),
    { id: 'users', position: { x: 650, y: 140 }, data: { label: `${recommendation.reason.similar_users} similar users` } },
  ]

  const edges: Edge[] = [
    ...recommendation.reason.liked.slice(0, 3).map((_, index) => ({ id: `liked-${index}-rec`, source: `liked-${index}`, target: 'rec', animated: true })),
    ...recommendation.reason.genres.slice(0, 3).map((_, index) => ({ id: `genre-${index}-score`, source: `genre-${index}`, target: 'score', animated: true })),
    { id: 'rec-score', source: 'rec', target: 'score', animated: true },
    { id: 'users-score', source: 'users', target: 'score', animated: true },
  ]

  return (
    <div className="graph-panel">
      <ReactFlow nodes={nodes} edges={edges} fitView>
        <Background color="#7c3aed" gap={18} />
        <MiniMap pannable zoomable />
        <Controls />
      </ReactFlow>
    </div>
  )
}
