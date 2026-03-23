import { useNavigate } from 'react-router-dom'
import PredictionBadge from './PredictionBadge'

export default function FlightTable({ flights }) {
  const navigate = useNavigate()

  if (!flights.length) return <p style={{ color: '#888', padding: '16px 0' }}>No flights found.</p>

  return (
    <div style={{ overflowX: 'auto' }}>
      <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 14 }}>
        <thead>
          <tr style={{ background: '#f5f5f5', textAlign: 'left' }}>
            {['Flight', 'Carrier', 'Direction', 'Origin', 'Destination',
              'Scheduled', 'Status', 'Prediction', 'Est. Delay'].map(h => (
              <th key={h} style={{ padding: '10px 12px', borderBottom: '2px solid #ddd', whiteSpace: 'nowrap' }}>
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {flights.map((f, i) => (
            <tr key={f.id}
              onClick={() => f.flight_iata && navigate(`/flights/${f.flight_iata}`)}
              style={{
                background: i % 2 === 0 ? '#fff' : '#fafafa',
                borderBottom: '1px solid #eee',
                cursor: f.flight_iata ? 'pointer' : 'default',
              }}
              onMouseEnter={e => e.currentTarget.style.background = '#e8f0fe'}
              onMouseLeave={e => e.currentTarget.style.background = i % 2 === 0 ? '#fff' : '#fafafa'}
            >
              <td style={{ padding: '10px 12px', fontWeight: 600, color: '#1a73e8' }}>{f.flight_iata || '—'}</td>
              <td style={{ padding: '10px 12px' }}>{f.carrier_code || '—'}</td>
              <td style={{ padding: '10px 12px', textTransform: 'capitalize' }}>{f.direction}</td>
              <td style={{ padding: '10px 12px' }}>{f.origin_iata}</td>
              <td style={{ padding: '10px 12px' }}>{f.destination_iata}</td>
              <td style={{ padding: '10px 12px', whiteSpace: 'nowrap' }}>
                {f.scheduled_time ? new Date(f.scheduled_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : '—'}
              </td>
              <td style={{ padding: '10px 12px' }}>{f.status || '—'}</td>
              <td style={{ padding: '10px 12px' }}>
                <PredictionBadge prediction={f.prediction} />
              </td>
              <td style={{ padding: '10px 12px' }}>
                {f.prediction?.is_delayed && f.prediction?.delay_minutes
                  ? `~${Math.round(f.prediction.delay_minutes)} min`
                  : '—'}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
