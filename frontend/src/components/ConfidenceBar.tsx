export function ConfidenceBar({ label, value }: { label: string; value: number }) {
  return (
    <div className="confidence-row">
      <span>{label}</span>
      <div className="confidence-track">
        <div className="confidence-fill" style={{ width: `${Math.max(0, Math.min(value, 100))}%` }} />
      </div>
      <strong>{Math.round(value)}%</strong>
    </div>
  )
}
