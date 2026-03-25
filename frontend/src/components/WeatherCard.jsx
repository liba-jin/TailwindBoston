export default function WeatherCard({ weather }) {
    return (
      <div style={{
        background: weather.bad_weather_flag ? '#fff3e0' : '#e8f5e9',
        border: `1px solid ${weather.bad_weather_flag ? '#ffb74d' : '#81c784'}`,
        borderRadius: 10,
        padding: '16px 20px',
        minWidth: 260,
      }}>
        <h3 style={{ margin: '0 0 10px', fontSize: 15 }}>
          🌤️ Current Weather — KBOS
        </h3>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '4px 16px', fontSize: 13 }}>
          <span>🌡️ Temp</span>       <strong>{weather.temperature_f ?? '—'}°F</strong>
          <span>💧 Humidity</span>   <strong>{weather.relative_humidity ?? '—'}%</strong>
          <span>👁️ Visibility</span> <strong>{weather.visibility_miles ?? '—'} mi</strong>
          <span>💨 Wind</span>       <strong>{weather.wind_speed_mph ?? '—'} mph</strong>
          <span>🌧️ Precip</span>     <strong>{weather.precipitation_in ?? '—'} in</strong>
          <span>☁️ Sky</span>        <strong>{weather.sky_conditions || '—'}</strong>
        </div>
        {weather.bad_weather_flag && (
          <div style={{ marginTop: 10, color: '#e65100', fontWeight: 600, fontSize: 13 }}>
            ⚠️ Adverse weather conditions
          </div>
        )}
      </div>
    )
  }
  