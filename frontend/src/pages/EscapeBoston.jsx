import { useState } from 'react'
import { chatEscapeBoston, planEscapeBoston } from '../services/api'

const INITIAL_MESSAGE = {
  role: 'assistant',
  text: 'Where and when are you thinking of going? Enter a destination, or click Lucky Landing to try your luck.',
}

const INITIAL_DRAFT = {
  origin: 'BOS',
  destination: null,
  departure_date: null,
  budget: null,
  mode: 'search',
  preference: 'balanced',
}

export default function EscapeBoston() {
  const [messages, setMessages] = useState([INITIAL_MESSAGE])
  const [draft, setDraft] = useState(INITIAL_DRAFT)
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [response, setResponse] = useState(null)
  const [hasStarted, setHasStarted] = useState(false)

  const pushMessage = (role, text) => {
    setMessages(prev => [...prev, { role, text }])
  }

  const startTryYourLuck = async () => {
    if (loading) return
    setHasStarted(true)
    setInput('')
    setError('')
    setResponse(null)

    const luckyDraft = {
      ...INITIAL_DRAFT,
      mode: 'try_luck',
      destination: null,
      departure_date: daysFromToday(21),
      budget: null,
      preference: 'balanced',
    }

    setDraft(luckyDraft)
    pushMessage('user', 'Lucky Landing')
    pushMessage('assistant', 'I am generating a Lucky Landing set with flexible one-way options, prioritizing cheap and punctual flights.')

    await runPlanner(luckyDraft)
  }

  const onSubmit = async (event) => {
    event.preventDefault()
    if (!input.trim() || loading) return

    const answer = input.trim()
    setInput('')
    setError('')
    setResponse(null)
    if (!hasStarted) setHasStarted(true)

    pushMessage('user', answer)
    setLoading(true)

    try {
      const result = await chatEscapeBoston({
        message: answer,
        trip_draft: draft,
      })

      const data = result.data
      if (data.trip_draft) {
        setDraft(data.trip_draft)
      }
      pushMessage('assistant', data.message)

      if (data.type === 'results' && data.recommendations) {
        setResponse({
          message: data.message,
          recommendations: data.recommendations,
        })
      }

      if (data.type === 'error') {
        setError(data.message)
      }
    } catch (err) {
      const message = err?.response?.data?.detail || 'Tailwind Boston could not complete that coordinator step yet.'
      setError(message)
      pushMessage('assistant', 'Something went wrong while processing that message. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const runPlanner = async (planDraft) => {
    setLoading(true)
    try {
      const payload = {
        origin: 'BOS',
        destination: planDraft.mode === 'try_luck' ? null : planDraft.destination,
        departure_date: planDraft.departure_date,
        budget: planDraft.budget,
        mode: planDraft.mode,
        preference: planDraft.preference,
      }

      const result = await planEscapeBoston(payload)
      setResponse(result.data)
      pushMessage('assistant', 'I found a set of ranked options. Here are the best ones.')
    } catch (err) {
      setError(err?.response?.data?.detail || 'Tailwind Boston could not build an itinerary yet.')
      pushMessage('assistant', 'Something went wrong while planning that trip. Please refresh and try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(180deg, #f8fafc 0%, #f8fafc 60%, #f1f5f9 100%)',
      color: '#0f172a',
    }}>
      {!hasStarted ? (
        <LandingView
          input={input}
          setInput={setInput}
          onSubmit={onSubmit}
          loading={loading}
          startTryYourLuck={startTryYourLuck}
        />
      ) : (
        <ConversationView
          messages={messages}
          input={input}
          setInput={setInput}
          onSubmit={onSubmit}
          loading={loading}
          error={error}
          response={response}
        />
      )}
    </div>
  )
}

function LandingView({ input, setInput, onSubmit, loading, startTryYourLuck }) {
  return (
    <div style={{
      minHeight: '100vh',
      display: 'grid',
      placeItems: 'center',
      padding: '24px',
    }}>
      <div style={{ width: '100%', maxWidth: 920, textAlign: 'center' }}>
        <div style={{ marginBottom: 34 }}>
          <LogoMark />
          <div style={{ marginTop: 18, fontSize: 78, lineHeight: 1, fontWeight: 300, letterSpacing: -2.5, color: '#102a43' }}>
            Tailwind
          </div>
          <div style={{ marginTop: 8, fontSize: 22, letterSpacing: 13, textTransform: 'lowercase', color: '#6b7c93', paddingLeft: 14 }}>
            boston
          </div>
          <div style={{ marginTop: 30, fontSize: 30, lineHeight: 1.25, color: '#102a43', fontWeight: 400 }}>
            Where is on your mind?
          </div>
        </div>

        <form onSubmit={onSubmit} style={{
          display: 'flex',
          alignItems: 'center',
          gap: 14,
          background: '#fff',
          border: '1px solid rgba(148, 163, 184, 0.24)',
          boxShadow: '0 18px 50px rgba(15, 23, 42, 0.08)',
          borderRadius: 999,
          padding: '14px 18px',
        }}>
          <button type="button" style={iconButtonStyle} aria-label="Quick actions">
            +
          </button>
          <input
            value={input}
            onChange={event => setInput(event.target.value)}
            placeholder="MIA on 2026-05-08 under 350, or SEA next Friday"
            disabled={loading}
            style={{
              flex: 1,
              border: 'none',
              outline: 'none',
              fontSize: 24,
              background: 'transparent',
              color: '#102a43',
            }}
          />
          <button
            type="submit"
            disabled={loading}
            style={{
              border: 'none',
              background: '#eef2ff',
              color: '#102a43',
              borderRadius: 999,
              padding: '12px 18px',
              fontSize: 18,
              cursor: 'pointer',
            }}
          >
            {loading ? '...' : 'Go'}
          </button>
          <button
            type="button"
            onClick={startTryYourLuck}
            disabled={loading}
            style={{
              border: '1px solid rgba(148, 163, 184, 0.18)',
              background: '#f8fafc',
              color: '#102a43',
              borderRadius: 999,
              padding: '12px 18px',
              fontSize: 18,
              cursor: 'pointer',
              whiteSpace: 'nowrap',
            }}
          >
            Lucky Landing
          </button>
        </form>

        <p style={{
          marginTop: 16,
          color: '#6b7280',
          fontSize: 14,
          lineHeight: 1.6,
          maxWidth: 720,
          marginInline: 'auto',
        }}>
          Tailwind Boston helps you choose the ideal flight with less friction, clearer ranking, and a more talkable coordinator that can guide you from vague travel intent to a ranked set of flights.
        </p>
      </div>
    </div>
  )
}

function ConversationView({
  messages,
  input,
  setInput,
  onSubmit,
  loading,
  error,
  response,
}) {
  return (
    <div style={{ maxWidth: 1080, margin: '0 auto', padding: '32px 20px 56px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 14, marginBottom: 22 }}>
        <LogoMark small />
        <div>
          <div style={{ fontSize: 28, fontWeight: 300, letterSpacing: -1.4, color: '#102a43' }}>Tailwind</div>
          <div style={{ fontSize: 12, letterSpacing: 6, textTransform: 'lowercase', color: '#6b7c93', paddingLeft: 2 }}>boston</div>
        </div>
      </div>

      <div style={{
        display: 'grid',
        gap: 14,
        marginBottom: 24,
        maxWidth: 760,
      }}>
        {messages.map((message, index) => (
          <ChatBubble key={index} role={message.role} text={message.text} />
        ))}
      </div>

      <form onSubmit={onSubmit} style={{
        display: 'flex',
        alignItems: 'center',
        gap: 14,
        background: '#fff',
        border: '1px solid rgba(148, 163, 184, 0.24)',
        boxShadow: '0 18px 50px rgba(15, 23, 42, 0.08)',
        borderRadius: 999,
        padding: '12px 16px',
        marginBottom: 16,
      }}>
        <button type="button" style={iconButtonStyle} aria-label="Quick actions">
          +
        </button>
        <input
          value={input}
          onChange={event => setInput(event.target.value)}
          placeholder="Say where and when you want to fly from Boston"
          disabled={loading}
          style={{
            flex: 1,
            border: 'none',
            outline: 'none',
            fontSize: 18,
            background: 'transparent',
            color: '#102a43',
          }}
        />
        <button
          type="submit"
          disabled={loading}
          style={{
            border: 'none',
            background: '#eef2ff',
            color: '#102a43',
            borderRadius: 999,
            padding: '10px 16px',
            fontSize: 16,
            cursor: 'pointer',
          }}
        >
          {loading ? '...' : 'Send'}
        </button>
      </form>

      {error && <p style={{ color: '#b91c1c', marginBottom: 20 }}>{error}</p>}

      {response && (
        <section style={{ marginTop: 34 }}>
          <div style={{ marginBottom: 16, color: '#475569', fontSize: 15 }}>{response.message}</div>
          <div style={{ display: 'grid', gap: 14 }}>
            {response.recommendations.map((flight) => (
              <article key={flight.flight_id} style={{
                background: '#fff',
                border: '1px solid rgba(148, 163, 184, 0.18)',
                borderRadius: 20,
                padding: 18,
                boxShadow: '0 14px 34px rgba(15, 23, 42, 0.05)',
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', gap: 16, flexWrap: 'wrap' }}>
                  <div>
                    <p style={{ fontSize: 12, color: '#0f766e', fontWeight: 700, textTransform: 'uppercase', letterSpacing: 1.2 }}>
                      Rank #{flight.rank}
                    </p>
                    <h3 style={{ fontSize: 22, margin: '4px 0 8px' }}>
                      {flight.airline} {flight.flight_number}
                    </h3>
                    <p style={{ color: '#475569' }}>
                      {flight.origin} to {flight.destination} | {flight.stops === 0 ? 'Nonstop' : `${flight.stops} stop`}
                    </p>
                    <p style={{ color: '#64748b', marginTop: 6, fontSize: 14 }}>
                      Depart {formatDate(flight.departure_time)}
                    </p>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <p style={{ fontSize: 34, fontWeight: 700, color: '#0f172a' }}>${flight.price_usd}</p>
                    <p style={{ color: '#475569' }}>Overall score: {flight.overall_score}</p>
                  </div>
                </div>

                <div style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))',
                  gap: 10,
                  marginTop: 14,
                }}>
                  <Metric label="Duration" value={`${flight.duration_minutes} min`} />
                  <Metric label="Punctuality" value={`${flight.punctuality_score}/100`} />
                  <Metric label="Delay chance" value={`${Math.round(flight.delay_probability * 100)}%`} />
                  <Metric label="Predicted delay" value={`${flight.predicted_delay_minutes} min`} />
                </div>

                <p style={{ marginTop: 14, color: '#334155', lineHeight: 1.6 }}>{flight.explanation}</p>
              </article>
            ))}
          </div>
        </section>
      )}
    </div>
  )
}

function ChatBubble({ role, text }) {
  const isAssistant = role === 'assistant'
  return (
    <div style={{
      justifySelf: isAssistant ? 'start' : 'end',
      maxWidth: '90%',
      padding: '15px 18px',
      borderRadius: 22,
      background: isAssistant ? '#ffffff' : '#102a43',
      color: isAssistant ? '#1e293b' : '#fff',
      border: isAssistant ? '1px solid rgba(148, 163, 184, 0.18)' : 'none',
      boxShadow: '0 10px 24px rgba(15, 23, 42, 0.05)',
      lineHeight: 1.55,
      whiteSpace: 'pre-wrap',
    }}>
      {text}
    </div>
  )
}

function Metric({ label, value }) {
  return (
    <div style={{
      background: '#f8fafc',
      borderRadius: 14,
      padding: '10px 12px',
      border: '1px solid #e2e8f0',
    }}>
      <div style={{ fontSize: 12, color: '#64748b', marginBottom: 4 }}>{label}</div>
      <div style={{ fontWeight: 700, color: '#0f172a' }}>{value}</div>
    </div>
  )
}

function LogoMark({ small = false }) {
  const width = small ? 66 : 170
  const height = small ? 42 : 108
  return (
    <svg width={width} height={height} viewBox="0 0 220 132" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <path d="M31 77C60 101 118 108 168 77C183 68 194 54 201 37C198 67 183 92 158 108C119 132 60 131 31 77Z" fill="#102A43"/>
      <path d="M68 91C102 103 141 95 171 62C183 49 191 35 194 20C194 48 182 73 161 89C134 111 98 112 68 91Z" fill="#284B63"/>
      <path d="M82 74C111 82 137 72 159 49" stroke="#102A43" strokeWidth="4.8" strokeLinecap="round"/>
      <path d="M113 55L113 82" stroke="#4F6D7A" strokeWidth="4"/>
      <path d="M128 57L128 79" stroke="#4F6D7A" strokeWidth="4"/>
      <path d="M143 62L143 75" stroke="#4F6D7A" strokeWidth="4"/>
      <path d="M98 67L98 83" stroke="#4F6D7A" strokeWidth="4"/>
      <path d="M83 75L83 84" stroke="#4F6D7A" strokeWidth="4"/>
    </svg>
  )
}

function daysFromToday(daysAhead) {
  const date = new Date()
  date.setDate(date.getDate() + daysAhead)
  return date.toISOString().slice(0, 10)
}

function formatDate(value) {
  return new Date(value).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
}

const iconButtonStyle = {
  border: 'none',
  background: 'transparent',
  fontSize: 38,
  lineHeight: 1,
  color: '#102a43',
  cursor: 'pointer',
  padding: '0 8px 2px',
}
