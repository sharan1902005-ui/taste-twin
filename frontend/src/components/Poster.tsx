export function Poster({ src, title }: { src: string; title: string }) {
  return <img className="poster" src={src} alt={`${title} poster`} loading="lazy" />
}
