import { useState } from 'react'

// Each die is a real CSS 3D cube. FACE_ANGLES gives the cube rotation (in
// degrees, normalized to [0, 360)) that brings the given value's face to
// the front, facing the viewer.
const FACE_ANGLES = {
  1: { x: 0, y: 0 },
  2: { x: 0, y: 90 },
  3: { x: 90, y: 0 },
  4: { x: 270, y: 0 },
  5: { x: 0, y: 270 },
  6: { x: 0, y: 180 },
}

const DOT_LAYOUTS = {
  1: ['g'],
  2: ['a', 'b'],
  3: ['a', 'g', 'b'],
  4: ['a', 'c', 'd', 'b'],
  5: ['a', 'c', 'd', 'b', 'g'],
  6: ['a', 'c', 'd', 'b', 'e', 'f'],
}

const ROLL_DURATION_MS = 900

function Face({ value, faceClass }) {
  return (
    <div className={`die-face ${faceClass}`}>
      {DOT_LAYOUTS[value].map((area) => (
        <span key={area} className="pip" style={{ gridArea: area }} />
      ))}
    </div>
  )
}

function Die3D({ rotation }) {
  return (
    <div className="die-scene">
      <div
        className="die-cube"
        style={{ transform: `rotateX(${rotation.x}deg) rotateY(${rotation.y}deg)` }}
      >
        <Face value={1} faceClass="face-front" />
        <Face value={6} faceClass="face-back" />
        <Face value={2} faceClass="face-right" />
        <Face value={5} faceClass="face-left" />
        <Face value={3} faceClass="face-top" />
        <Face value={4} faceClass="face-bottom" />
      </div>
    </div>
  )
}

function randomTurns() {
  return (2 + Math.floor(Math.random() * 2)) * 360
}

function nextRotation(current, targetValue) {
  const target = FACE_ANGLES[targetValue]
  const forwardTo = (from, to) => (((to - (from % 360)) % 360) + 360) % 360
  return {
    x: current.x + randomTurns() + forwardTo(current.x, target.x),
    y: current.y + randomTurns() + forwardTo(current.y, target.y),
  }
}

function DiceRoller() {
  const [dice, setDice] = useState([1, 1])
  const [rotations, setRotations] = useState([{ x: 0, y: 0 }, { x: 0, y: 0 }])
  const [rolling, setRolling] = useState(false)

  function rollDice() {
    if (rolling) return
    const newDice = [1 + Math.floor(Math.random() * 6), 1 + Math.floor(Math.random() * 6)]
    setRotations((prev) => prev.map((r, i) => nextRotation(r, newDice[i])))
    setDice(newDice)
    setRolling(true)
    setTimeout(() => setRolling(false), ROLL_DURATION_MS)
  }

  const sum = dice[0] + dice[1]

  return (
    <section className="card">
      <h2>🎲 Dice Roller</h2>
      <div className="dice-row">
        <Die3D rotation={rotations[0]} />
        <Die3D rotation={rotations[1]} />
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
