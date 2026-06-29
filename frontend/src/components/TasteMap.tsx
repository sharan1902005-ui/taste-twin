import { useMemo } from 'react'
import Plot from 'react-plotly.js'
import type { TasteMapPoint } from '../types'

type PlotTrace = {
  x: number[]
  y: number[]
  text: string[]
  mode: string
  type: string
  name: string
  marker: Record<string, unknown>
  customdata: number[]
}

export function TasteMap({ points, selected, onSelect }: { points: TasteMapPoint[]; selected?: TasteMapPoint; onSelect: (userIndex: number) => void }) {
  const plotData = useMemo(() => {
    const groups = new Map<string, TasteMapPoint[]>()
    for (const point of points) groups.set(point.cluster_label, [...(groups.get(point.cluster_label) ?? []), point])
    const traces: PlotTrace[] = [...groups.entries()].map(([label, group]) => ({
      x: group.map((point) => point.x),
      y: group.map((point) => point.y),
      text: group.map((point) => `${point.cluster_label}<br>User ${point.user_index}<br>${point.favorite_anime.join(', ')}`),
      mode: 'markers',
      type: 'scattergl',
      name: label,
      marker: { size: 7, opacity: 0.72 },
      customdata: group.map((point) => point.user_index),
    }))
    if (selected) {
      traces.push({
        x: [selected.x],
        y: [selected.y],
        text: [`YOU<br>${selected.cluster_label}`],
        mode: 'markers+text',
        type: 'scatter',
        name: 'YOU',
        marker: { size: 16, color: '#EC4899', symbol: 'star', line: { color: '#ffffff', width: 2 } },
        customdata: [selected.user_index],
      })
    }
    return traces
  }, [points, selected])

  return (
    <div className="taste-map-frame">
      <Plot
        data={plotData}
        layout={{
          autosize: true,
          height: 520,
          paper_bgcolor: 'rgba(0,0,0,0)',
          plot_bgcolor: '#050509',
          font: { color: '#EDE9FE', family: 'Inter, system-ui, sans-serif' },
          margin: { l: 8, r: 8, t: 8, b: 8 },
          xaxis: { visible: false },
          yaxis: { visible: false },
          legend: { orientation: 'h', y: -0.05 },
          hoverlabel: { bgcolor: '#111827', bordercolor: '#7C3AED' },
        }}
        config={{ displayModeBar: false, responsive: true }}
        className="taste-plot"
        onClick={(event) => {
          const point = event.points?.[0]
          if (typeof point?.customdata === 'number') onSelect(point.customdata)
        }}
      />
    </div>
  )
}
