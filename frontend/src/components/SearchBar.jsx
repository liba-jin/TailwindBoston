import { useState } from 'react'

const inputStyle = {
  padding: '8px 12px',
  borderRadius: 6,
  border: '1px solid #ddd',
  fontSize: 14,
  outline: 'none',
  width: '100%',
  boxSizing: 'border-box',
}

const labelStyle = {
  fontSize: 12,
  fontWeight: 600,
  color: '#555',
  marginBottom: 4,
  display: 'block',
}

export default function SearchBar({ onSearch, onClear }) {
  const [tab, setTab] = useState('route')

  // Route search
  const [from, setFrom]   = useState('')
  const [to, setTo]       = useState('')
  const [date, setDate]   = useState('')

  // Flight / PNR search
  const [flightNo, setFlightNo] = useState('')
  const [flightDate, setFlightDate] = useState('')
  const [pnr, setPnr]   = useState('')

  const handleRouteSearch = () => {
    onSearch({ type: 'route', from: from.trim().toUpperCase(), to: to.trim().toUpperCase(), date })
  }

  const handleFlightSearch = () => {
    onSearch({ type: 'flight', flightNo: flightNo.trim().toUpperCase(), date: flightDate, pnr: pnr.trim().toUpperCase() })
  }

  const handleClear = () => {
    setFrom(''); setTo(''); setDate('')
    setFlightNo(''); setFlightDate(''); setPnr('')
    onClear()
  }

  const tabStyle = (active) => ({
    padding: '8px 20px',
    borderRadius: '6px 6px 0 0',
    border: '1px solid #ddd',
    borderBottom: active ? '1px solid #fff' : '1px solid #ddd',
    background: active ? '#fff' : '#f5f5f5',
    cursor: 'pointer',
    fontWeight: active ? 600 : 400,
    color: active ? '#1a73e8' : '#555',
    fontSize: 14,
    marginRight: 4,
  })

  return (
    <div style={{ marginBottom: 24 }}>
      {/* Tabs */}
      <div style={{ display: 'flex', borderBottom: '1px solid #ddd' }}>
        <button style={tabStyle(tab === 'route')}  onClick={() => setTab('route')}>
          🗺️ Search by Route
        </button>
        <button style={tabStyle(tab === 'flight')} onClick={() => setTab('flight')}>
          🔍 Search by Flight / PNR
        </button>
      </div>

      {/* Panel */}
      <div style={{
        border: '1px solid #ddd', borderTop: 'none',
        borderRadius: '0 6px 6px 6px',
        padding: 16, background: '#fff',
      }}>

        {tab === 'route' && (
          <div style={{ display: 'flex', gap: 12, alignItems: 'flex-end', flexWrap: 'wrap' }}>
            <div style={{ flex: 1, minWidth: 120 }}>
              <label style={labelStyle}>From (IATA)</label>
              <input style={inputStyle} placeholder="e.g. BOS" value={from}
                onChange={e => setFrom(e.target.value)} maxLength={5} />
            </div>
            <div style={{ flex: 1, minWidth: 120 }}>
              <label style={labelStyle}>To (IATA)</label>
              <input style={inputStyle} placeholder="e.g. JFK" value={to}
                onChange={e => setTo(e.target.value)} maxLength={5} />
            </div>
            <div style={{ flex: 1, minWidth: 140 }}>
              <label style={labelStyle}>Date</label>
              <input style={inputStyle} type="date" value={date}
                onChange={e => setDate(e.target.value)} />
            </div>
            <button onClick={handleRouteSearch} style={{
              padding: '8px 20px', borderRadius: 6, border: 'none',
              background: '#1a73e8', color: '#fff', fontWeight: 600,
              cursor: 'pointer', fontSize: 14, whiteSpace: 'nowrap',
            }}>
              Search
            </button>
            <button onClick={handleClear} style={{
              padding: '8px 16px', borderRadius: 6,
              border: '1px solid #ddd', background: '#fff',
              cursor: 'pointer', fontSize: 14,
            }}>
              Clear
            </button>
          </div>
        )}

        {tab === 'flight' && (
          <div style={{ display: 'flex', gap: 12, alignItems: 'flex-end', flexWrap: 'wrap' }}>
            <div style={{ flex: 1, minWidth: 140 }}>
              <label style={labelStyle}>Flight Number</label>
              <input style={inputStyle} placeholder="e.g. AA1234" value={flightNo}
                onChange={e => setFlightNo(e.target.value)} />
            </div>
            <div style={{ flex: 1, minWidth: 140 }}>
              <label style={labelStyle}>Date</label>
              <input style={inputStyle} type="date" value={flightDate}
                onChange={e => setFlightDate(e.target.value)} />
            </div>
            <div style={{
              display: 'flex', alignItems: 'center',
              color: '#999', fontWeight: 600, fontSize: 13, paddingBottom: 2,
            }}>
              OR
            </div>
            <div style={{ flex: 1, minWidth: 140 }}>
              <label style={labelStyle}>PNR / Booking Ref</label>
              <input style={inputStyle} placeholder="e.g. ABC123" value={pnr}
                onChange={e => setPnr(e.target.value)} />
            </div>
            <button onClick={handleFlightSearch} style={{
              padding: '8px 20px', borderRadius: 6, border: 'none',
              background: '#1a73e8', color: '#fff', fontWeight: 600,
              cursor: 'pointer', fontSize: 14, whiteSpace: 'nowrap',
            }}>
              Search
            </button>
            <button onClick={handleClear} style={{
              padding: '8px 16px', borderRadius: 6,
              border: '1px solid #ddd', background: '#fff',
              cursor: 'pointer', fontSize: 14,
            }}>
              Clear
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
