import { NavLink, Outlet } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Brain, GitBranch, Home, Info, Map, Radar, Star } from 'lucide-react'
import { health } from '../services/api'

const links = [
  { to: '/', label: 'Home', icon: Home },
  { to: '/rate', label: 'Rate Anime', icon: Star },
  { to: '/recommendations', label: 'Recommendations', icon: Radar },
  { to: '/universe', label: 'Taste Universe', icon: Map },
  { to: '/twin', label: 'Taste Twin', icon: GitBranch },
  { to: '/about', label: 'About', icon: Info },
]

export function AppLayout() {
  const healthQuery = useQuery({ queryKey: ['health'], queryFn: health, retry: false })
  const isOnline = healthQuery.data?.status === 'ok'

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><Brain size={24} /><span>Taste Twin</span></div>
        <div className="health-chip"><span className={isOnline ? 'online' : ''} />{isOnline ? 'API Online' : 'Demo Mode'}</div>
        <nav>{links.map(({ to, label, icon: Icon }) => <NavLink key={to} to={to}><Icon size={18} />{label}</NavLink>)}</nav>
      </aside>
      <header className="topbar">
        <div className="brand"><Brain size={22} /><span>Taste Twin</span></div>
      </header>
      <motion.main className="main-stage" initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.32 }}>
        <Outlet />
      </motion.main>
      <nav className="bottom-nav">{links.slice(0, 5).map(({ to, label, icon: Icon }) => <NavLink key={to} to={to} aria-label={label}><Icon size={20} /></NavLink>)}</nav>
    </div>
  )
}
