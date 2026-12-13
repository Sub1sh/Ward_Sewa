import { useState } from 'react'
import { askAssistant } from '../api'

export default function Assistant() {
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event) {
    event.preventDefault()
    setBusy(true); setError(''); setResult(null)
    try {
      // Replace these demo IDs with a real municipality/ward selector.
      const data = await askAssistant(question, 1, 1)
      setResult(data)
    } catch (e) { setError(e.message) }
    finally { setBusy(false) }
  }

  return <section id="assistant" className="section assistant">
    <h2>Ward Sewa Assistant</h2>
    <p>Ask about services listed in verified ward records.</p>
    <form onSubmit={submit}>
      <input value={question} onChange={e => setQuestion(e.target.value)}
        placeholder="Example: What documents are needed?" required />
      <button disabled={busy}>{busy ? 'Please wait…' : 'Ask'}</button>
    </form>
    {error && <p className="error">{error}</p>}
    {result && <div className="answer"><p>{result.answer}</p>
      {result.sources?.map((source, i) => <article key={i}>
        <b>{source.title}</b><p>{source.description}</p>
        {source.required_documents && <p>Documents: {source.required_documents}</p>}
        {source.fee && <p>Fee: {source.fee}</p>}
        {source.source && <small>Source: {source.source}</small>}
      </article>)}
    </div>}
  </section>
}
