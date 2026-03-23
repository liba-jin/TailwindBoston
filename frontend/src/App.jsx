import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import EscapeBoston from './pages/EscapeBoston'

export default function App() {
  return (
    <BrowserRouter>
      <nav style={{
        background: '#f8fafc',
        padding: '18px 24px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        borderBottom: '1px solid rgba(148, 163, 184, 0.14)',
      }}>
        <Link
          to="/"
          style={{
            color: '#102a43',
            fontWeight: 600,
            fontSize: 16,
            textDecoration: 'none',
            letterSpacing: 0.2,
          }}
        >
          Tailwind Boston
        </Link>
      </nav>

      <Routes>
        <Route path="/" element={<EscapeBoston />} />
        <Route path="/escape-boston" element={<EscapeBoston />} />
      </Routes>
    </BrowserRouter>
  )
}
