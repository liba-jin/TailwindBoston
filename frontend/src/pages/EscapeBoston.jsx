import { useEffect, useState } from 'react'
import { chatEscapeBoston, generateGuidancePlan, planEscapeBoston } from '../services/api'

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
  const [guidanceChoice, setGuidanceChoice] = useState(null)
  const [guidanceSlots, setGuidanceSlots] = useState([])
  const [guidancePreference, setGuidancePreference] = useState('culture')
  const [guidanceLoading, setGuidanceLoading] = useState(false)
  const [guidanceResult, setGuidanceResult] = useState(null)
  const [selectedGuidanceFlightId, setSelectedGuidanceFlightId] = useState(null)

  const pushMessage = (role, text) => {
    setMessages(prev => [...prev, { role, text }])
  }

  const chooseGuidanceFlight = (flightId) => {
    setSelectedGuidanceFlightId(flightId)
    setGuidanceChoice(null)
    setGuidanceSlots([])
    setGuidancePreference('culture')
    setGuidanceResult(null)
  }

  useEffect(() => {
    setGuidanceChoice(null)
    setGuidanceSlots([])
    setGuidancePreference('culture')
    setGuidanceResult(null)
    setSelectedGuidanceFlightId(null)
  }, [response?.recommendations?.[0]?.flight_id])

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

  const toggleGuidanceSlot = (slot) => {
    setGuidanceSlots(prev => (
      prev.includes(slot) ? prev.filter(item => item !== slot) : [...prev, slot]
    ))
  }

  const buildGuidancePlan = async () => {
    if (!response?.recommendations?.length || guidanceSlots.length === 0 || guidanceLoading || !selectedGuidanceFlightId) return

    setGuidanceLoading(true)
    setError('')

    try {
      const chosenFlight = response.recommendations.find((flight) => flight.flight_id === selectedGuidanceFlightId)
      if (!chosenFlight) return
      const result = await generateGuidancePlan({
        chosen_flight: chosenFlight,
        destination: chosenFlight.destination,
        selected_slots: guidanceSlots,
        preference: guidancePreference,
      })
      setGuidanceResult(result.data)
      pushMessage('assistant', result.data.message)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Tailwind Boston could not build a trip plan yet.')
    } finally {
      setGuidanceLoading(false)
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
          guidanceChoice={guidanceChoice}
          setGuidanceChoice={setGuidanceChoice}
          guidanceSlots={guidanceSlots}
          toggleGuidanceSlot={toggleGuidanceSlot}
          guidancePreference={guidancePreference}
          setGuidancePreference={setGuidancePreference}
          guidanceLoading={guidanceLoading}
          guidanceResult={guidanceResult}
          buildGuidancePlan={buildGuidancePlan}
          selectedGuidanceFlightId={selectedGuidanceFlightId}
          setSelectedGuidanceFlightId={chooseGuidanceFlight}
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
  guidanceChoice,
  setGuidanceChoice,
  guidanceSlots,
  toggleGuidanceSlot,
  guidancePreference,
  setGuidancePreference,
  guidanceLoading,
  guidanceResult,
  buildGuidancePlan,
  selectedGuidanceFlightId,
  setSelectedGuidanceFlightId,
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

                <div style={{ marginTop: 14 }}>
                  <button
                    type="button"
                    onClick={() => setSelectedGuidanceFlightId(flight.flight_id)}
                    style={selectedGuidanceFlightId === flight.flight_id ? primaryChipStyle : secondaryChipStyle}
                  >
                    {selectedGuidanceFlightId === flight.flight_id ? 'Selected for trip plan' : 'Choose this flight'}
                  </button>
                </div>
              </article>
            ))}
          </div>

          <div style={{
            marginTop: 28,
            background: '#fff',
            border: '1px solid rgba(148, 163, 184, 0.18)',
            borderRadius: 20,
            padding: 18,
            boxShadow: '0 14px 34px rgba(15, 23, 42, 0.05)',
          }}>
            <div style={{ fontSize: 22, marginBottom: 8, color: '#102a43' }}>Need a plan for your trip?</div>
            <p style={{ marginTop: 0, color: '#475569', lineHeight: 1.6 }}>
              {selectedGuidanceFlightId
                ? 'Tell the Guidance Agent when you are free over the next week and what kind of trip mood you want.'
                : 'Choose one flight first, then the Guidance Agent will build the plan around that destination.'}
            </p>

            <div style={{ display: 'flex', gap: 10, marginBottom: 18, flexWrap: 'wrap' }}>
              <button
                type="button"
                onClick={() => setGuidanceChoice(true)}
                disabled={!selectedGuidanceFlightId}
                style={guidanceChoice === true ? primaryChipStyle : disabledChipStyle(!selectedGuidanceFlightId)}
              >
                Yes, build a plan
              </button>
              <button
                type="button"
                onClick={() => setGuidanceChoice(false)}
                disabled={!selectedGuidanceFlightId}
                style={guidanceChoice === false ? primaryChipStyle : disabledChipStyle(!selectedGuidanceFlightId)}
              >
                No thanks
              </button>
            </div>

            {guidanceChoice === true && selectedGuidanceFlightId && (
              <div>
                <div style={{ marginBottom: 10, fontWeight: 600, color: '#102a43' }}>
                  Availability in the next 7 days
                </div>
                <div style={{ display: 'grid', gap: 12, marginBottom: 18 }}>
                  {buildNextWeekSlots().map(({ dateLabel, slots }) => (
                    <div key={dateLabel} style={{ display: 'grid', gap: 8 }}>
                      <div style={{ fontSize: 14, color: '#475569', fontWeight: 600 }}>{dateLabel}</div>
                      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                        {slots.map((slot) => (
                          <button
                            key={slot.value}
                            type="button"
                            onClick={() => toggleGuidanceSlot(slot.value)}
                            style={guidanceSlots.includes(slot.value) ? primaryChipStyle : secondaryChipStyle}
                          >
                            {slot.label}
                          </button>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>

                <div style={{ marginBottom: 10, fontWeight: 600, color: '#102a43' }}>
                  Trip preference
                </div>
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 18 }}>
                  {['culture', 'nature', 'food', 'relaxation', 'nightlife'].map((item) => (
                    <button
                      key={item}
                      type="button"
                      onClick={() => setGuidancePreference(item)}
                      style={guidancePreference === item ? primaryChipStyle : secondaryChipStyle}
                    >
                      {capitalize(item)}
                    </button>
                  ))}
                </div>

                <button
                  type="button"
                  disabled={guidanceLoading || guidanceSlots.length === 0 || !selectedGuidanceFlightId}
                  onClick={buildGuidancePlan}
                  style={{
                    border: 'none',
                    background: '#102a43',
                    color: '#fff',
                    borderRadius: 999,
                    padding: '12px 18px',
                    fontSize: 15,
                    cursor: guidanceLoading || guidanceSlots.length === 0 || !selectedGuidanceFlightId ? 'not-allowed' : 'pointer',
                    opacity: guidanceLoading || guidanceSlots.length === 0 || !selectedGuidanceFlightId ? 0.55 : 1,
                  }}
                >
                  {guidanceLoading ? 'Building your plan...' : 'Generate tourist plan'}
                </button>
              </div>
            )}

            {guidanceResult && (
              <div style={{ marginTop: 24 }}>
                <div style={{ fontSize: 18, fontWeight: 600, color: '#102a43', marginBottom: 8 }}>
                  Guidance Agent Plan for {guidanceResult.destination}
                </div>
                <p style={{ color: '#475569', marginTop: 0 }}>
                  Preference: {capitalize(guidanceResult.preference)}
                </p>
                <div style={{ display: 'grid', gap: 12 }}>
                  {guidanceResult.plan.map((slotPlan) => (
                    <div key={slotPlan.slot} style={{
                      background: '#f8fafc',
                      borderRadius: 16,
                      border: '1px solid #e2e8f0',
                      padding: '14px 16px',
                    }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', gap: 12, flexWrap: 'wrap', marginBottom: 10 }}>
                        <div style={{ fontSize: 12, color: '#64748b' }}>{formatSlotLabel(slotPlan.slot)}</div>
                        <div style={{ fontSize: 12, color: '#475569', fontWeight: 600 }}>{slotPlan.slot_window}</div>
                      </div>
                      <div style={{ display: 'grid', gap: 10 }}>
                        {slotPlan.activities.map((activity, index) => (
                          <div key={`${slotPlan.slot}-${index}-${activity.place_name}`} style={{
                            background: '#fff',
                            borderRadius: 12,
                            border: '1px solid #e2e8f0',
                            padding: '12px 14px',
                          }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', gap: 12, flexWrap: 'wrap' }}>
                              <div style={{ fontSize: 12, color: '#0f766e', fontWeight: 700, textTransform: 'uppercase', letterSpacing: 1 }}>
                                Activity {index + 1}
                              </div>
                              <div style={{ fontSize: 13, color: '#334155', fontWeight: 600 }}>
                                {activity.start_time} - {activity.end_time} | Estimated {activity.estimated_duration_label}
                              </div>
                            </div>
                            <div style={{ fontSize: 16, fontWeight: 700, color: '#102a43', margin: '4px 0 6px' }}>{activity.title}</div>
                            <div style={{ fontSize: 14, color: '#0f172a', marginBottom: 4 }}>{activity.place_name}</div>
                            <div style={{ fontSize: 13, color: '#64748b', marginBottom: 8 }}>{activity.address}</div>
                            <div style={{ color: '#334155', lineHeight: 1.6 }}>{activity.reason}</div>
                          </div>
                        ))}
                        <div style={{
                          background: '#fff7ed',
                          borderRadius: 12,
                          border: '1px solid #fdba74',
                          padding: '12px 14px',
                        }}>
                          <div style={{ fontSize: 12, color: '#c2410c', fontWeight: 700, textTransform: 'uppercase', letterSpacing: 1, marginBottom: 6 }}>
                            Backup plan for this slot
                          </div>
                          <div style={{ fontSize: 16, fontWeight: 700, color: '#9a3412', marginBottom: 6 }}>{slotPlan.backup_plan.title}</div>
                          <div style={{ fontSize: 14, color: '#7c2d12', marginBottom: 4 }}>{slotPlan.backup_plan.place_name}</div>
                          <div style={{ fontSize: 13, color: '#9a3412', marginBottom: 8 }}>{slotPlan.backup_plan.address}</div>
                          <div style={{ color: '#7c2d12', lineHeight: 1.6 }}>{slotPlan.backup_plan.reason}</div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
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

function buildNextWeekSlots() {
  const labels = ['Morning', 'Afternoon', 'Evening']
  const values = ['morning', 'afternoon', 'evening']
  return Array.from({ length: 7 }, (_, index) => {
    const date = new Date()
    date.setDate(date.getDate() + index + 1)
    const iso = date.toISOString().slice(0, 10)
    return {
      dateLabel: date.toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' }),
      slots: values.map((value, slotIndex) => ({
        value: `${iso}|${value}`,
        label: labels[slotIndex],
      })),
    }
  })
}

function capitalize(value) {
  return value.charAt(0).toUpperCase() + value.slice(1)
}

function formatDate(value) {
  return new Date(value).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
}

function formatSlotLabel(value) {
  if (value === 'unassigned') return 'Flexible'
  const [date, dayPart] = value.split('|')
  const formatted = new Date(date).toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' })
  return `${formatted} - ${capitalize(dayPart)}`
}

function groupGuidancePlan(plan) {
  const grouped = new Map()
  plan.forEach((item) => {
    if (!grouped.has(item.slot)) grouped.set(item.slot, [])
    grouped.get(item.slot).push(item)
  })
  return Array.from(grouped.entries()).map(([slot, items]) => ({ slot, items }))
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

const primaryChipStyle = {
  border: 'none',
  background: '#102a43',
  color: '#fff',
  borderRadius: 999,
  padding: '10px 14px',
  fontSize: 14,
  cursor: 'pointer',
}

const secondaryChipStyle = {
  border: '1px solid rgba(148, 163, 184, 0.24)',
  background: '#f8fafc',
  color: '#102a43',
  borderRadius: 999,
  padding: '10px 14px',
  fontSize: 14,
  cursor: 'pointer',
}

function disabledChipStyle(disabled) {
  return disabled
    ? {
        ...secondaryChipStyle,
        opacity: 0.5,
        cursor: 'not-allowed',
      }
    : secondaryChipStyle
}


