import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { HashRouter, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import './styles.css'
import Agents from './pages/Agents'
import Command from './pages/Command'
import Compliance from './pages/Compliance'
import Money from './pages/Money'
import { Analytics, Competitors, Ideas, Niche } from './pages/Phase2'
import { ScriptStudio, ShortsStudio, VideoProduction } from './pages/Production'
import { Publishing } from './pages/Publishing'
import Settings from './pages/Settings'

const PAGES = [
  ['/', 'Command Center', Command],
  ['/niche', 'Niche Intelligence', Niche],
  ['/competitors', 'Competitor Analysis', Competitors],
  ['/ideas', 'Content Ideas', Ideas],
  ['/scripts', 'Script Studio', ScriptStudio],
  ['/videos', 'Video Production', VideoProduction],
  ['/shorts', 'Shorts Studio', ShortsStudio],
  ['/publishing', 'Publishing Calendar', Publishing],
  ['/agents', 'Agent Monitoring', Agents],
  ['/analytics', 'Analytics', Analytics],
  ['/money', 'Financial Management', Money],
  ['/compliance', 'Compliance', Compliance],
  ['/settings', 'Settings', Settings],
]

function Title() {
  const { pathname } = useLocation()
  return <h1>{(PAGES.find(([p]) => p === pathname) || PAGES[0])[1]}</h1>
}

function App() {
  return (
    <HashRouter>
      <div className="shell">
        <nav>
          <div className="brand">AI Creator OS</div>
          {PAGES.map(([p, label]) => <NavLink key={p} to={p} end>{label}</NavLink>)}
        </nav>
        <main>
          <Title />
          <Routes>{PAGES.map(([p, , C]) => <Route key={p} path={p} element={<C />} />)}</Routes>
        </main>
      </div>
    </HashRouter>
  )
}

createRoot(document.getElementById('root')).render(<StrictMode><App /></StrictMode>)
