import { Routes, Route, Navigate, Link } from 'react-router-dom'
import { useVersionCheck } from './hooks/useVersionCheck'
import Layout from './components/Layout'
import Home from './pages/Home'
import Stats from './pages/Stats'
import Schedule from './pages/Schedule'
import Roster from './pages/Roster'
import Coaches from './pages/Coaches'
import SupportTeam from './pages/SupportTeam'
import History from './pages/History'
import Photos from './pages/Photos'
import PastSeasons from './pages/PastSeasons'

function App() {
  useVersionCheck()
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/stats" element={<Stats />} />
        <Route path="/schedule" element={<Schedule />} />
        {/* Weekly articles were retired Dec 2026. Old links land on the home page. */}
        <Route path="/recaps" element={<Navigate to="/" replace />} />
        <Route path="/roster" element={<Roster />} />
        <Route path="/coaches" element={<Coaches />} />
        <Route path="/support-team" element={<SupportTeam />} />
        <Route path="/support" element={<SupportTeam />} />
        <Route path="/team-info" element={<Navigate to="/" replace />} />
        <Route path="/history" element={<History />} />
        <Route path="/photos" element={<Photos />} />
        <Route path="/past-seasons" element={<PastSeasons />} />
        <Route path="/past-seasons/:year" element={<PastSeasons />} />
        <Route
          path="*"
          element={
            <div className="page-container text-center py-16">
              <h1 className="text-3xl font-bold text-gray-900 mb-2" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>Page not found</h1>
              <p className="text-gray-600 mb-6">That address is not part of the site.</p>
              <Link to="/" className="inline-flex items-center px-4 py-2 rounded-lg bg-edina-green-dark text-white font-medium hover:bg-edina-forest">Go to the home page</Link>
            </div>
          }
        />
      </Routes>
    </Layout>
  )
}

export default App
