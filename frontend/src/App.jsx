import { useEffect, useState } from 'react'
import './App.css'

const exampleQuestions = [
  "What are the stages in Sri Lanka's gem and jewellery value chain?",
  'How long must dealers retain transaction records?',
  'Which authority regulates Sri Lanka’s gem and jewellery sector?',
]

function App() {
  const [theme, setTheme] = useState(
    () => localStorage.getItem('copilot-theme') || 'light',
  )
  const [query, setQuery] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    localStorage.setItem('copilot-theme', theme)
  }, [theme])

  async function askQuestion(question = query) {
    const cleanedQuestion = question.trim()

    if (!cleanedQuestion || isLoading) {
      return
    }

    setQuery(cleanedQuestion)
    setResult(null)
    setError('')
    setIsLoading(true)

    try {
      const response = await fetch('/api/ask', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: cleanedQuestion,
          top_k: 3,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'The request could not be completed.')
      }

      setResult(data)
    } catch (requestError) {
      setError(
        requestError.message ||
          'Could not reach the API. Check that the backend is running.',
      )
    } finally {
      setIsLoading(false)
    }
  }

  function handleSubmit(event) {
    event.preventDefault()
    askQuestion()
  }

  function toggleTheme() {
    setTheme(theme === 'light' ? 'dark' : 'light')
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Copilot home">
          <span className="brand-mark">EC</span>
          <span>Engineering Docs Copilot</span>
        </a>

        <div className="header-actions">
          <button
            className="theme-toggle"
            type="button"
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === 'light' ? 'night' : 'day'} mode`}
          >
            <span aria-hidden="true">{theme === 'light' ? '☾' : '☀'}</span>
            {theme === 'light' ? 'Night mode' : 'Day mode'}
          </button>

          <span className="status-badge">
            <span className="status-dot" />
            Sri Lanka gems knowledge base
          </span>
        </div>
      </header>

      <section className="hero">
        <p className="eyebrow">DOCUMENT-ASSISTED RESEARCH</p>
        <h1>Ask the gems and jewellery sector.</h1>
        <p className="hero-description">
          Get answers grounded in Sri Lankan industry and regulatory documents,
          with sources you can check.
        </p>

        <form className="question-form" onSubmit={handleSubmit}>
          <label className="sr-only" htmlFor="question">
            Your question
          </label>
          <textarea
            id="question"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Ask a question about the Sri Lankan gems and jewellery sector..."
            rows={3}
            maxLength={1000}
          />
          <div className="form-footer">
            <span className="character-count">{query.length}/1000</span>
            <button
              className="ask-button"
              type="submit"
              disabled={!query.trim() || isLoading}
            >
              {isLoading ? 'Finding an answer…' : 'Ask copilot'}
              {!isLoading && <span aria-hidden="true">→</span>}
            </button>
          </div>
        </form>

        <div className="examples">
          <span className="examples-label">Try asking</span>
          {exampleQuestions.map((question) => (
            <button
              className="example-button"
              key={question}
              type="button"
              onClick={() => askQuestion(question)}
              disabled={isLoading}
            >
              {question}
            </button>
          ))}
        </div>
      </section>

      {isLoading && (
        <section className="response-card loading-card" aria-live="polite">
          <span className="loading-indicator" />
          <div>
            <h2>Searching the documents</h2>
            <p>Retrieving relevant passages and preparing a grounded answer.</p>
          </div>
        </section>
      )}

      {error && (
        <section className="response-card error-card" role="alert">
          <h2>We couldn’t get an answer</h2>
          <p>{error}</p>
        </section>
      )}

      {result && (
        <section className="response-card answer-card" aria-live="polite">
          <div className="answer-heading">
            <div>
              <p className="eyebrow">COPILOT RESPONSE</p>
              <h2>Your answer</h2>
            </div>
            <span className="grounded-badge">Source-grounded</span>
          </div>

          <p className="answer-text">{result.answer}</p>

          {result.sources?.length > 0 && (
            <div className="sources-section">
              <h3>Sources</h3>
              <div className="source-list">
                {result.sources.map((source, index) => (
                  <article
                    className="source-item"
                    key={source.chunk_id || `${source.title}-${index}`}
                  >
                    <span className="source-number">
                      {source.source_number ?? index + 1}
                    </span>
                    <div className="source-details">
                      <h4>{source.title || 'Source document'}</h4>
                      <p>
                        {source.page_number
                          ? `Page ${source.page_number}`
                          : source.source_path}
                      </p>
                      {source.source_url && (
                        <a
                          href={source.source_url}
                          target="_blank"
                          rel="noreferrer"
                        >
                          Open original document
                          <span aria-hidden="true"> ↗</span>
                        </a>
                      )}
                    </div>
                  </article>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      <footer className="page-footer">
        Answers are generated from the retrieved documents. Check the cited
        source for important decisions.
      </footer>
    </main>
  )
}

export default App