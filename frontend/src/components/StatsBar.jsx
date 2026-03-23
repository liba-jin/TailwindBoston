export default function StatsBar({ stats }) {
    const items = [
      { label: 'Total Flights', value: stats.total,      color: '#1a73e8' },
      { label: 'On Time',       value: stats.on_time,    color: '#2e7d32' },
      { label: 'Delayed',       value: stats.delayed,    color: '#c62828' },
      { label: 'Delay Rate',    value: `${stats.delay_rate}%`, color: '#e65100' },
    ]
    return (
      <div style={{ display: 'flex', gap: 12, marginBottom: 24, flexWrap: 'wrap' }}>
        {items.map(item => (
          <div key={item.label} style={{
            background: '#fff',
            border: '1px solid #e0e0e0',
            borderRadius: 10,
            padding: '14px 20px',
            minWidth: 120,
            textAlign: 'center',
          }}>
            <div style={{ fontSize: 26, fontWeight: 700, color: item.color }}>{item.value}</div>
            <div style={{ fontSize: 12, color: '#666', marginTop: 2 }}>{item.label}</div>
          </div>
        ))}
      </div>
    )
  }