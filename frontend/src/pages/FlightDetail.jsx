import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { getFlights, getPredictions, getCurrentWeather } from '../services/api'

export default function FlightDetail() {
  const { flightIata } = useParams()
  const [flight,     setFlight]     = useState(null)
  const [prediction, setPrediction] = useState(null)
  const [weather,    setWeather]    = useState(null)
  const [loading,    setLoading]    = useState(true)

  useEffect(() => {
    (async () => {
      try {
        const [fl, pr, wt] = await Promise.all([
          getFlights('all'),
          getPredictions(),
          getCurrentWeather(),
        ])
        setFlight(fl.data.find(f => f.flight_iata === flightIata) || null)
        setPrediction(pr.data.find(p => p.flight_iata === flightIata) || null)
        setWeather(wt.data)
      } catch (e) {
        console.error(e)
      }
      setLoading(false)
    })()
  }, [flightIata])

  if (loading) return <div style={{ padding: 32 }}>Loading...</div>
  if (!flight) return <div style={{ padding: 32 }}>Flight {flightIata} not found. <Link to="/">Back</Link></div>

  const Row = ({ label, value }) => (
    <div style={{ display: 'flex', borderBottom: '1px solid #eee', padding: '10px 0' }}>
      <span style={{ width: 200, color: '#666', fontSize: 14 }}>{label}</span>
      <strong style={{ fontSize: 14 }}>{value ?? '—'}</strong>
    </div>
  )

  const delayed = prediction?.is_delayed

  return (
    <div style={{ maxWidth: 700, margin: '32px auto', padding: '0 16px' }}>
      <Link to="/" style={{ color: '#1a73e8', fontSize: 14 }}>← Back to Dashboard</Link>

      <h2 style={{ marginTop: 16 }}>Flight {flightIata}</h2>

      {prediction && (
        <div style={{
          padding: '16px 20px',
          borderRadius: 10,
          marginBottom: 24,
          background: delayed ? '#fdecea' : '#e6f4ea',
          border: `1px solid ${delayed ? '#ef9a9a' : '#a5d6a7'}`,
        }}>
          <div style={{ fontSize: 20, fontWeight: 700, color: delayed ? '#c62828' : '#2e7d32' }}>
            {delayed ? '🔴 Predicted: DELAYED' : '🟢 Predicted: ON-TIME'}
          </div>
          {delayed && prediction.delay_minutes && (
            <div style={{ marginTop: 6, color: '#666' }}>
              Estimated delay: <strong>~{Math.round(prediction.delay_minutes)} minutes</strong>
            </div>
          )}
          <div style={{ marginTop: 4, color: '#666', fontSize: 13 }}>
            Model confidence: {prediction.confidence ? `${(prediction.confidence * 100).toFixed(1)}%` : '—'}
          </div>
        </div>
      )}

      <h3 style={{ marginBottom: 8 }}>Flight Details</h3>
      <div style={{ background: '#fff', border: '1px solid #eee', borderRadius: 10, padding: '0 16px', marginBottom: 24 }}>
        <Row label="Flight"       value={flight.flight_iata} />
        <Row label="Carrier"      value={flight.carrier_code} />
        <Row label="Direction"    value={flight.direction} />
        <Row label="Origin"       value={flight.origin_iata} />
        <Row label="Destination"  value={flight.destination_iata} />
        <Row label="Scheduled"    value={flight.scheduled_time ? new Date(flight.scheduled_time).toLocaleString() : null} />
        <Row label="Estimated"    value={flight.estimated_time ? new Date(flight.estimated_time).toLocaleString() : null} />
        <Row label="Status"       value={flight.status} />
        <Row label="Terminal"     value={flight.terminal} />
        <Row label="Gate"         value={flight.gate} />
      </div>

      {weather && (
        <>
          <h3 style={{ marginBottom: 8 }}>Weather at Departure — KBOS</h3>
          <div style={{ background: '#fff', border: '1px solid #eee', borderRadius: 10, padding: '0 16px' }}>
            <Row label="Temperature"    value={`${weather.temperature_f}°F`} />
            <Row label="Humidity"       value={`${weather.relative_humidity}%`} />
            <Row label="Visibility"     value={`${weather.visibility_miles} mi`} />
            <Row label="Wind Speed"     value={`${weather.wind_speed_mph} mph`} />
            <Row label="Precipitation"  value={`${weather.precipitation_in} in`} />
            <Row label="Sky Conditions" value={weather.sky_conditions} />
            <Row label="Adverse Weather" value={weather.bad_weather_flag ? '⚠️ Yes' : '✅ No'} />
          </div>
        </>
      )}
    </div>
  )
}