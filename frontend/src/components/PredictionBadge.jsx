export default function PredictionBadge({ prediction }) {
    if (!prediction) return <span style={{ color: '#999' }}>Pending</span>
  
    const delayed = prediction.is_delayed
    return (
      <span style={{
        display: 'inline-block',
        padding: '3px 10px',
        borderRadius: 12,
        fontSize: 12,
        fontWeight: 600,
        background: delayed ? '#fdecea' : '#e6f4ea',
        color:      delayed ? '#c62828' : '#2e7d32',
      }}>
        {delayed ? '🔴 DELAYED' : '🟢 ON-TIME'}
      </span>
    )
  }