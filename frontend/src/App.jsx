import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import FlightDetail from './pages/FlightDetail'

export default function App() {
  return (
    <BrowserRouter>
      <nav style={{
        background: '#1a1a2e',
        padding: '12px 24px',
        display: 'flex',
        alignItems: 'center',
        gap: 24,
      }}>
        <span style={{ color: '#fff', fontWeight: 700, fontSize: 16 }}>
          ✈️ BOS Delay Predictor
        </span>
        <Link to="/"        style={{ color: '#90caf9', textDecoration: 'none', fontSize: 14 }}>Dashboard</Link>
        <Link to="/flights" style={{ color: '#90caf9', textDecoration: 'none', fontSize: 14 }}>Flights</Link>
        <span style={{ marginLeft: 'auto', color: '#666', fontSize: 12 }}>
          Boston Logan International Airport
        </span>
      </nav>

      <Routes>
        <Route path="/"         element={<Dashboard />} />
        <Route path="/flights"  element={<Dashboard />} />
        <Route path="/flights/:flightIata" element={<FlightDetail />} />
      </Routes>
    </BrowserRouter>
  )
}