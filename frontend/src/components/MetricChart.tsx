import Plot from 'react-plotly.js'

export function BarChart({ title, labels, values }: { title: string; labels: string[]; values: number[] }) {
  return (
    <div className="chart-card">
      <h3>{title}</h3>
      <Plot
        data={[{ x: values, y: labels, type: 'bar', orientation: 'h', marker: { color: '#7c3aed' } }]}
        layout={{
          height: 280,
          margin: { l: 90, r: 20, t: 10, b: 30 },
          paper_bgcolor: 'rgba(0,0,0,0)',
          plot_bgcolor: 'rgba(0,0,0,0)',
          font: { color: '#e2e8f0' },
          xaxis: { gridcolor: 'rgba(255,255,255,0.08)' },
          yaxis: { gridcolor: 'rgba(255,255,255,0.04)' },
        }}
        config={{ displayModeBar: false, responsive: true }}
      />
    </div>
  )
}

export function PieChart({ title, labels, values }: { title: string; labels: string[]; values: number[] }) {
  return (
    <div className="chart-card">
      <h3>{title}</h3>
      <Plot
        data={[{ labels, values, type: 'pie', hole: 0.52 }]}
        layout={{
          height: 280,
          margin: { l: 12, r: 12, t: 10, b: 10 },
          paper_bgcolor: 'rgba(0,0,0,0)',
          plot_bgcolor: 'rgba(0,0,0,0)',
          font: { color: '#e2e8f0' },
          showlegend: true,
        }}
        config={{ displayModeBar: false, responsive: true }}
      />
    </div>
  )
}
