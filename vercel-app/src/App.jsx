import { useState, useRef, useEffect } from 'react'

const DICE_FACES = ['⚀', '⚁', '⚂', '⚃', '⚄', '⚅']
const ROLL_DURATION_MS = 800
const ROLL_TICK_MS = 80

function Die({ value, rolling }) {
  return (
    <span className={`die ${rolling ? 'rolling' : ''}`}>
      {DICE_FACES[value - 1]}
    </span>
  )
}

function DiceRoller() {
  const [dice, setDice] = useState([1, 1])
  const [rolling, setRolling] = useState(false)
  const intervalRef = useRef(null)

  useEffect(() => () => clearInterval(intervalRef.current), [])

  function rollDice() {
    if (rolling) return
    setRolling(true)
    const startedAt = Date.now()

    intervalRef.current = setInterval(() => {
      setDice([
        1 + Math.floor(Math.random() * 6),
        1 + Math.floor(Math.random() * 6),
      ])

      if (Date.now() - startedAt >= ROLL_DURATION_MS) {
        clearInterval(intervalRef.current)
        const finalDice = [
          1 + Math.floor(Math.random() * 6),
          1 + Math.floor(Math.random() * 6),
        ]
        setDice(finalDice)
        setRolling(false)
      }
    }, ROLL_TICK_MS)
  }

  const sum = dice[0] + dice[1]

  return (
    <section className="card">
      <h2>🎲 Dice Roller</h2>
      <div className="dice-row">
        <Die value={dice[0]} rolling={rolling} />
        <Die value={dice[1]} rolling={rolling} />
      </div>
      <p className="result-line">
        Result: <strong>{dice[0]}</strong> + <strong>{dice[1]}</strong> = <strong>{sum}</strong>
      </p>
      <button onClick={rollDice} disabled={rolling}>
        {rolling ? 'Rolling…' : 'Roll dice'}
      </button>
    </section>
  )
}

function WeatherLookup() {
  const [city, setCity] = useState('')
  const [temperature, setTemperature] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  async function getTemperature() {
    if (!city.trim()) return
    setLoading(true)
    setError(null)
    setTemperature(null)
    try {
      const res = await fetch(`/api/weather?city=${encodeURIComponent(city.trim())}`)
      const data = await res.json()
      if (!res.ok) {
        throw new Error(data.error || 'Could not fetch weather for that city.')
      }
      setTemperature(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter') getTemperature()
  }

  return (
    <section className="card">
      <h2>🌤️ Weather Lookup</h2>
      <div className="weather-row">
        <input
          type="text"
          placeholder="Enter a city name"
          value={city}
          onChange={(e) => setCity(e.target.value)}
          onKeyDown={handleKeyDown}
        />
        <button onClick={getTemperature} disabled={loading}>
          {loading ? 'Loading…' : 'Get temperature'}
        </button>
      </div>
      {temperature && (
        <p className="result-line">
          Current temperature in <strong>{temperature.city}</strong>:{' '}
          <strong>{temperature.temperature_c}°C</strong>
        </p>
      )}
      {error && <p className="error-line">{error}</p>}
    </section>
  )
}

export default function App() {
  return (
    <main className="app">
      <h1>Dice &amp; Weather Demo</h1>
      <DiceRoller />
      <WeatherLookup />
    </main>
  )
}
