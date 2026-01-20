import React, { useState } from 'react'
import './App.css'

function App() {
  const [fromCity, setFromCity] = useState('')
  const [toCities, setToCities] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleSearch = async (e) => {
    e.preventDefault()
    
    if (!fromCity.trim() || !toCities.trim()) {
      setError('Please fill in both departure and destination cities')
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    // Parse destination cities (comma or newline separated)
    const destinationList = toCities
      .split(/[,\n]/)
      .map(city => city.trim())
      .filter(city => city.length > 0)

    if (destinationList.length === 0) {
      setError('Please provide at least one destination city')
      setLoading(false)
      return
    }

    try {
      const response = await fetch('http://localhost:8000/api/search', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          from_city: fromCity.trim(),
          to_cities: destinationList,
        }),
      })

      let data
      try {
        data = await response.json()
      } catch (parseError) {
        throw new Error('Server returned invalid response. Make sure backend is running on port 8000.')
      }

      if (!response.ok) {
        throw new Error(data.error || `Server error: ${response.status}`)
      }

      setResult(data)
    } catch (err) {
      if (err.message.includes('fetch')) {
        setError('Cannot connect to server. Make sure backend is running on http://localhost:8000')
      } else {
        setError(err.message || 'An error occurred while searching for flights')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <h1>
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style={{verticalAlign: 'middle', marginRight: '10px'}}>
              <path d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z" fill="currentColor"/>
            </svg>
            Flight Optimizer
          </h1>
          <p>Find the cheapest flight per kilometer</p>
        </header>

        <form onSubmit={handleSearch} className="search-form">
          <div className="form-group">
            <label htmlFor="from-city">Departure City</label>
            <input
              id="from-city"
              type="text"
              value={fromCity}
              onChange={(e) => setFromCity(e.target.value)}
              placeholder="e.g., London"
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label htmlFor="to-cities">Destination Cities</label>
            <textarea
              id="to-cities"
              value={toCities}
              onChange={(e) => setToCities(e.target.value)}
              placeholder="e.g., Paris, Berlin, Rome (one per line or comma-separated)"
              rows="4"
              disabled={loading}
            />
            <small>Enter multiple cities separated by commas or new lines</small>
          </div>

          <button type="submit" disabled={loading} className="search-button">
            {loading ? 'Searching...' : 'Find Best Flight'}
          </button>
        </form>

        {error && (
          <div className="error-message">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" style={{verticalAlign: 'middle', marginRight: '8px', display: 'inline-block'}}>
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z" fill="currentColor"/>
            </svg>
            {error}
          </div>
        )}

        {result && (
          <div className="result-card">
            <h2>Best Flight Found</h2>
            <div className="result-content">
              <div className="result-item">
                <span className="result-label">Destination:</span>
                <span className="result-value">{result.destination}</span>
              </div>
              <div className="result-item">
                <span className="result-label">Price per Kilometer:</span>
                <span className="result-value highlight">${result.price_per_km}/km</span>
              </div>
              <div className="result-item">
                <span className="result-label">Total Price:</span>
                <span className="result-value">${result.total_price}</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
