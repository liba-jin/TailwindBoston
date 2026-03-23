import { useEffect, useState } from 'react'
import { getFlights, getCurrentWeather, getPredictions, getPredictionStats } from '../services/api'
import FlightTable from '../components/FlightTable'
import WeatherCard from '../components/WeatherCard'
import StatsBar from '../components/StatsBar'
import SearchBar from '../components/SearchBar'

export default function Dashboard() {
  const [flights,     setFlights]     = useState([])
  const [weather,     setWeather]     = useState(null)
  const [predictions, setPredictions] = useState([])
  const [stats,       setStats]       = useState(null)
  const [direction,   setDirection]   = useState('all')
  const [loading,     setLoading]     = useState(true)
  const [searchFilter, setSearchFilter] = useState(null)
  const [searchMsg,    setSearchMsg]    = useState('')

  const load = async () => {
    setLoading(true)
    const safe = (promise) => promise.catch(() => null)
    const [f, w, p, s] = await Promise.all([
      safe(getFlights(direction)),
      safe(getCurrentWeather()),
      safe(getPredictions()),
      safe(getPredictionStats()),
    ])
    if (f) setFlights(f.data)
    if (w) setWeather(w.data)
    if (p) setPredictions(p.data)
    if (s) setStats(s.data)
    setLoading(false)
  }

  useEffect(() => { load() }, [direction])

  // Merge predictions into flights
  const flightsWithPreds = flights.map(f => ({
    ...f,
    prediction: predictions.find(p => p.flight_iata === f.flight_iata)
  }))

  // Apply search filter
  const filteredFlights = (() => {
    if (!searchFilter) return flightsWithPreds

    if (searchFilter.type === 'route') {
      return flightsWithPreds.filter(f => {
        const matchFrom = !searchFilter.from || f.origin_iata?.toUpperCase().includes(searchFilter.from)
        const matchTo   = !searchFilter.to   || f.destination_iata?.toUpperCase().includes(searchFilter.to)
        const matchDate = !searchFilter.date  || f.scheduled_time?.startsWith(searchFilter.date)
        return matchFrom && matchTo && matchDate
      })
    }

    if (searchFilter.type === 'flight') {
      // PNR takes priority if filled
      if (searchFilter.pnr) {
        return flightsWithPreds.filter(f =>
          f.flight_iata?.toUpperCase().includes(searchFilter.pnr)
        )
      }
      return flightsWithPreds.filter(f => {
        const matchFlight = !searchFilter.flightNo || f.flight_iata?.toUpperCase().includes(searchFilter.flightNo)
        const matchDate   = !searchFilter.date      || f.scheduled_time?.startsWith(searchFilter.date)
        return matchFlight && matchDate
      })
    }

    return flightsWithPreds
  })()

  const handleSearch = (filter) => {
    setSearchFilter(filter)
    const hasInput = Object.entries(filter)
      .filter(([k]) => k !== 'type')
      .some(([, v]) => v)
    setSearchMsg(hasInput ? '' : 'Please enter at least one search field.')
  }

  const handleClear = () => {
    setSearchFilter(null)
    setSearchMsg('')
  }

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: '24px 16px' }}>
      <h1 style={{ fontSize: 24, fontWeight: 600, marginBottom: 4 }}>
        ✈️ BOS Flight Delay Predictor
      </h1>
      <p style={{ color: '#666', marginBottom: 24 }}>
        Boston Logan International Airport — Live Predictions
      </p>

      {stats && <StatsBar stats={stats} />}

      <div style={{ display: 'flex', gap: 16, marginBottom: 24, flexWrap: 'wrap' }}>
        {weather && <WeatherCard weather={weather} />}
      </div>

      {/* Search Bar */}
      <SearchBar onSearch={handleSearch} onClear={handleClear} />

      {searchMsg && (
        <p style={{ color: '#e65100', fontSize: 13, marginBottom: 12 }}>{searchMsg}</p>
      )}

      {/* Direction filter + Refresh */}
      <div style={{ display: 'flex', gap: 8, marginBottom: 16, alignItems: 'center' }}>
        {['all', 'departure', 'arrival'].map(d => (
          <button key={d}
            onClick={() => setDirection(d)}
            style={{
              padding: '6px 16px',
              borderRadius: 6,
              border: '1px solid #ddd',
              background: direction === d ? '#1a73e8' : '#fff',
              color:      direction === d ? '#fff'    : '#333',
              cursor: 'pointer',
              fontWeight: direction === d ? 600 : 400,
            }}>
            {d.charAt(0).toUpperCase() + d.slice(1)}
          </button>
        ))}
        <button onClick={load} style={{
          marginLeft: 'auto', padding: '6px 16px',
          borderRadius: 6, border: '1px solid #ddd',
          background: '#fff', cursor: 'pointer'
        }}>
          🔄 Refresh
        </button>
      </div>

      {searchFilter && (
        <p style={{ fontSize: 13, color: '#555', marginBottom: 8 }}>
          Showing <strong>{filteredFlights.length}</strong> result{filteredFlights.length !== 1 ? 's' : ''}
        </p>
      )}

      {loading
        ? <p>Loading flights...</p>
        : <FlightTable flights={filteredFlights} />
      }
    </div>
  )
}
