export function AboutPage() {
  return (
    <section className="page-enter">
      <p className="terminal-label">Architecture</p>
      <h1>Hybrid AI recommendation architecture</h1>
      <div className="architecture-flow">
        {['Ratings', 'SVD', 'Content Embeddings', 'Hybrid Ranker', 'Explainability', 'Taste Map'].map((item) => <div key={item}>{item}</div>)}
      </div>
      <div className="feature-grid">
        <article className="glass-card"><h3>Collaborative Filtering</h3><p>Learns latent taste vectors from user-anime interactions.</p></article>
        <article className="glass-card"><h3>Semantic Content</h3><p>Uses metadata embeddings to understand genre, studio, source, and themes.</p></article>
        <article className="glass-card"><h3>Evidence First</h3><p>Explanations come from computed overlaps, neighbors, and trace scores.</p></article>
      </div>
    </section>
  )
}
