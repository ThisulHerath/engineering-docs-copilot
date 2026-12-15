import { useEffect, useRef, useState } from 'react'
import './App.css'

const topics = [
  { icon: 'layers', name: 'Industry overview', audience: 'learn', question: "What are the stages in Sri Lanka's gem and jewellery value chain?" },
  { icon: 'gem', name: 'Gems and craftsmanship', audience: 'learn', question: 'What does lapidary work involve in the Sri Lankan gem industry?' },
  { icon: 'globe', name: 'Export procedures', audience: 'export', question: 'What steps does EDB describe for exporting gemstones from Sri Lanka?' },
  { icon: 'document', name: 'Dealer licensing', audience: 'export', question: 'What documents does NGJA list for a new gem dealer licence?' },
  { icon: 'shield', name: 'Compliance records', audience: 'export', question: 'How long must gem and jewellery dealers retain transaction records?' },
  { icon: 'building', name: 'Industry authorities', audience: 'learn', question: 'What role does NGJA play in the Sri Lankan gem and jewellery sector?' },
]

const paths = {
  gem: <><path d="M3 9 7 4h10l4 5-9 12L3 9Z" /><path d="M3 9h18M7 4l5 17 5-17M7 4l5 5 5-5" /></>,
  layers: <><path d="m3 8 9-5 9 5-9 5-9-5Z" /><path d="m3 12 9 5 9-5M3 16l9 5 9-5" /></>,
  globe: <><circle cx="12" cy="12" r="9" /><path d="M3 12h18M12 3c5 5 5 13 0 18-5-5-5-13 0-18Z" /></>,
  document: <><path d="M6 3h8l5 5v13H6zM14 3v6h5M9 13h7M9 17h7" /></>,
  shield: <><path d="m12 3 8 3v6c0 5-4 8-8 10-4-2-8-5-8-10V6l8-3Z" /><path d="m9 12 2 2 4-5" /></>,
  building: <><path d="M3 9 12 3l9 6H3ZM5 19h14M3 21h18M7 10v8M12 10v8M17 10v8" /></>,
  moon: <path d="M20 15a8 8 0 0 1-11-11 9 9 0 1 0 11 11Z" />,
  sun: <><circle cx="12" cy="12" r="4" /><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2" /></>,
  arrow: <><path d="M4 12h15m-6-6 6 6-6 6" /></>,
  search: <><circle cx="10.5" cy="10.5" r="6.5" /><path d="m16 16 5 5" /></>,
  external: <><path d="M13 4h7v7M20 4 10 14M10 5H5v15h15v-6" /></>,
}

function Icon({ name, size = 20 }) {
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.65" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]}</svg>
}

function GemArtwork() {
  return (
    <svg className="gem-art" viewBox="0 0 440 270" role="img" aria-label="Illustration of a faceted blue sapphire">
      <defs>
        <linearGradient id="gem-base" x1="0" y1="0" x2="1" y2="1"><stop stopColor="#8ce6e6" /><stop offset=".45" stopColor="#168ca7" /><stop offset="1" stopColor="#123b71" /></linearGradient>
        <linearGradient id="gem-light" x1="0" y1="0" x2="1" y2="1"><stop stopColor="#c9f9ee" /><stop offset="1" stopColor="#37a4bd" /></linearGradient>
        <radialGradient id="gem-glow"><stop stopColor="#45c4c2" stopOpacity=".35" /><stop offset="1" stopColor="#45c4c2" stopOpacity="0" /></radialGradient>
      </defs>
      <ellipse cx="235" cy="142" rx="190" ry="120" fill="url(#gem-glow)" />
      <g fill="none" stroke="#82d8d1" strokeOpacity=".22">
        <ellipse cx="230" cy="143" rx="190" ry="91" transform="rotate(-13 230 143)" />
        <ellipse cx="230" cy="143" rx="170" ry="76" transform="rotate(-13 230 143)" />
        <ellipse cx="230" cy="143" rx="146" ry="61" transform="rotate(-13 230 143)" />
        <path d="M29 185 409 94M75 224 361 59" strokeDasharray="3 6" />
      </g>
      <g stroke="#9de4e2" strokeWidth="1.2" strokeLinejoin="round">
        <path d="m111 104 52-50 100-13 61 43 17 63-83 82-97-42Z" fill="url(#gem-base)" />
        <path d="m111 104 52-50 25 53-42 24Z" fill="#3dabbc" />
        <path d="m163 54 100-13-35 49-40 17Z" fill="url(#gem-light)" />
        <path d="m263 41 61 43-57 23-39-17Z" fill="#399cb9" />
        <path d="m324 84 17 63-74-40Z" fill="#137391" />
        <path d="m111 104 35 27 15 56Z" fill="#176c91" />
        <path d="m146 131 42-24 40-17 39 17 74 40-83 82-97-42Z" fill="#125780" />
        <path d="m146 131 42-24 20 63-47 17Z" fill="#2087a7" />
        <path d="m188 107 40-17 39 17-59 63Z" fill="#47b2c4" />
        <path d="m267 107 74 40-83 82-50-59Z" fill="#165f91" />
        <path d="m161 187 47-17 50 59Z" fill="#1e7599" />
        <path d="m208 170 59-63-9 122Z" fill="#288eaf" />
        <path d="m163 54 25 53M263 41l4 66M146 131l62 39M267 107l-9 122" fill="none" />
      </g>
      <g fill="#c6f5e9"><path d="m91 66 2.5 8 8 2.5-8 2.5-2.5 8-2.5-8-8-2.5 8-2.5Z" /><path d="m357 49 2 6 6 2-6 2-2 6-2-6-6-2 6-2Z" /><circle cx="375" cy="175" r="2" /><circle cx="74" cy="157" r="2" /></g>
    </svg>
  )
}

function inlineText(text) {
  return text.split(/(\[\d+\]|\*\*[^*]+\*\*)/g).map((part, index) => {
    const citation = part.match(/^\[(\d+)\]$/)
    if (citation) return <a className="inline-citation" key={index} href={'#source-' + citation[1]}>{part}</a>
    if (part.startsWith('**') && part.endsWith('**')) return <strong key={index}>{part.slice(2, -2)}</strong>
    return part
  })
}

function AnswerText({ text }) {
  return <div className="answer-text">{String(text || '').split('\n').filter((line) => line.trim()).map((line, index) => {
    const trimmed = line.trim()
    if (/^#{1,4} /.test(trimmed)) return <h3 key={index}>{inlineText(trimmed.replace(/^#{1,4} /, ''))}</h3>
    if (/^[-*] /.test(trimmed)) return <p className="answer-bullet" key={index}>{inlineText(trimmed.slice(2))}</p>
    return <p key={index}>{inlineText(trimmed)}</p>
  })}</div>
}

function safeSourceUrl(source) {
  try {
    const url = new URL(source.source_url)
    if (!['https:', 'http:'].includes(url.protocol)) return null
    if (source.source_type === 'pdf' && source.page_number) url.hash = 'page=' + source.page_number
    return url.href
  } catch {
    return null
  }
}

function App() {
  const [theme, setTheme] = useState(() => {
    try { return localStorage.getItem('copilot-theme') === 'dark' ? 'dark' : 'light' } catch { return 'light' }
  })
  const [audience, setAudience] = useState('learn')
  const [query, setQuery] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const inputRef = useRef(null)
  const responseRef = useRef(null)

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    try { localStorage.setItem('copilot-theme', theme) } catch { /* Storage may be unavailable. */ }
  }, [theme])

  useEffect(() => {
    if (result || error) responseRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }, [result, error])

  async function askQuestion(event) {
    event.preventDefault()
    const question = query.trim()
    if (!question || isLoading) return
    setResult(null)
    setError('')
    setIsLoading(true)
    try {
      const response = await fetch('/api/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: question, top_k: 3 }),
      })
      const data = await response.json().catch(() => null)
      if (!response.ok || !data) {
        throw new Error(typeof data?.detail === 'string' ? data.detail : 'The service could not complete your request.')
      }
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not reach the research service.')
    } finally {
      setIsLoading(false)
    }
  }

  function selectTopic(topic) {
    setQuery(topic.question)
    inputRef.current?.focus()
  }

  return (
    <>
      <header className="site-header">
        <div className="header-inner">
          <a className="brand" href="/" aria-label="Lanka Gem Atlas home">
            <span className="brand-icon"><Icon name="gem" size={25} /></span>
            <span className="brand-copy"><strong>Lanka Gem Atlas</strong><small>Knowledge Copilot</small></span>
          </a>
          <div className="header-actions">
            <span className="header-label">Research workspace</span>
            <button className="theme-button" type="button" onClick={() => setTheme(theme === 'light' ? 'dark' : 'light')} aria-label={theme === 'light' ? 'Switch to night mode' : 'Switch to day mode'}>
              <Icon name={theme === 'light' ? 'moon' : 'sun'} size={18} />
              <span>{theme === 'light' ? 'Night mode' : 'Day mode'}</span>
            </button>
          </div>
        </div>
      </header>

      <main className="page">
        <section className="hero">
          <div className="hero-copy">
            <p className="hero-kicker"><span /> SRI LANKA · GEM KNOWLEDGE</p>
            <h1>Explore the gem &amp;<br className="desktop-break" /> jewellery sector.</h1>
            <p className="hero-description">Research the industry, export procedures and licensing with answers grounded in official documents.</p>
          </div>
          <div className="hero-art"><GemArtwork /><span className="art-caption">FIELD ATLAS / 01</span></div>
        </section>

        <div className="workspace">
          <div className="research-column">
            <section className="panel composer">
              <div className="section-heading">
                <span className="section-icon"><Icon name="search" /></span>
                <div><p className="overline">RESEARCH DESK</p><h2>Ask the copilot</h2></div>
              </div>
              <form onSubmit={askQuestion}>
                <label htmlFor="question">Your research question</label>
                <textarea ref={inputRef} id="question" value={query} onChange={(event) => setQuery(event.target.value)} maxLength={2000} rows={4} placeholder="e.g. What should a gem exporter know about the clearance process?" />
                <div className="composer-footer">
                  <span>{query.length} / 2000 characters</span>
                  <button className="submit-button" type="submit" disabled={!query.trim() || isLoading}>
                    {isLoading ? 'Researching…' : 'Ask copilot'} <Icon name="arrow" size={18} />
                  </button>
                </div>
              </form>
            </section>

            {isLoading && <section className="panel message-panel" role="status"><span className="spinner" /><div><h2>Researching documents</h2><p>Finding relevant passages and preparing your answer.</p></div></section>}
            {error && <section ref={responseRef} className="panel message-panel error-panel" role="alert"><div><h2>Couldn’t complete the request</h2><p>{error}</p><p>Check that the backend is running, then try again.</p></div></section>}
            {result && <section ref={responseRef} className="panel result-panel" aria-live="polite">
              <p className="overline">RESEARCH RESPONSE</p>
              <h2>Answer</h2>
              <AnswerText text={result.answer} />
              {result.sources?.length > 0 && <div className="sources">
                <h3>Source references <span>{result.sources.length}</span></h3>
                <div className="source-list">{result.sources.map((source, index) => {
                  const number = index + 1
                  const url = safeSourceUrl(source)
                  return <article className="source-card" id={'source-' + number} key={source.chunk_id || number}>
                    <span className="source-index">{number}</span>
                    <div><h4>{source.title || 'Source document'}</h4>
                      <p>{source.source_type?.toUpperCase() || 'DOCUMENT'}{source.page_number ? ' · Page ' + source.page_number : ''}</p>
                      {url && <a href={url} target="_blank" rel="noreferrer">Open original source <Icon name="external" size={14} /></a>}
                    </div>
                  </article>
                })}</div>
              </div>}
            </section>}
          </div>

          <aside className="panel topic-panel">
            <p className="overline">DISCOVER</p>
            <h2>Explore topics</h2>
            <p className="panel-description">Choose an interest to fill in a starting question.</p>
            <div className="audience-switch" aria-label="Topic audience">
              <button type="button" aria-pressed={audience === 'learn'} onClick={() => setAudience('learn')}>Learn the sector</button>
              <button type="button" aria-pressed={audience === 'export'} onClick={() => setAudience('export')}>Exporter desk</button>
            </div>
            <div className="topic-list">{topics.filter((topic) => topic.audience === audience).map((topic) =>
              <button className="topic-button" type="button" key={topic.name} onClick={() => selectTopic(topic)}>
                <span className="topic-icon"><Icon name={topic.icon} /></span>
                <span>{topic.name}</span>
                <Icon name="arrow" size={17} />
              </button>
            )}</div>
            <div className="evidence-note"><Icon name="shield" size={19} /><p>Follow the source links to confirm important details with the issuing authority.</p></div>
          </aside>
        </div>
        <footer className="page-footer"><span>Lanka Gem Atlas</span><span>Document research workspace</span></footer>
      </main>
    </>
  )
}

export default App
