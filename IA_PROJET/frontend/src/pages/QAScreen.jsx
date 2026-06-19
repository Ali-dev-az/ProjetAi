import { useState, useEffect, useRef } from 'react'
import medicalApi from '../services/api'

const TOTAL = 5

export default function QAScreen({ threadId, firstQuestion, onComplete }) {
  const [currentQuestion, setCurrentQuestion] = useState(firstQuestion || '')
  const [questionNumber,  setQuestionNumber]  = useState(1)
  const [answer,          setAnswer]          = useState('')
  const [history,         setHistory]         = useState([])
  const [loading,         setLoading]         = useState(false)
  const [error,           setError]           = useState('')
  const [analyzing,       setAnalyzing]       = useState(false)
  const bottomRef = useRef(null)

  useEffect(() => {
    if (firstQuestion) {
      setCurrentQuestion(firstQuestion)
    }
  }, [firstQuestion])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [history, currentQuestion])

  const handleSend = async () => {
    if (!answer.trim() || loading || analyzing) return

    const sentAnswer    = answer
    const sentQuestion  = currentQuestion
    const sentNumber    = questionNumber

    setAnswer('')
    setError('')
    setLoading(true)

    // Ajouter immédiatement à l'historique
    setHistory(prev => [...prev, { question: sentQuestion, answer: sentAnswer }])
    setCurrentQuestion('')

    try {
      const res  = await medicalApi.submitAnswer(threadId, sentAnswer)
      const data = res.data

      if (data.status === 'waiting_physician') {
        // Toutes les questions répondues → analyse en cours
        setLoading(false)
        setAnalyzing(true)
        setTimeout(() => {
          onComplete({
            status:            'waiting_physician',
            diagnosticSummary: data.diagnostic_summary || '',
            interimCare:       data.interim_care || '',
          })
        }, 1500)
        return
      }

      // Question suivante
      if (data.current_question) {
        setCurrentQuestion(data.current_question)
        setQuestionNumber(data.question_number || sentNumber + 1)
      }

    } catch (e) {
      setError("Erreur lors de l'envoi. Réessayez.")
      // Retirer le dernier ajout à l'historique en cas d'erreur
      setHistory(prev => prev.slice(0, -1))
      setCurrentQuestion(sentQuestion)
      setAnswer(sentAnswer)
    } finally {
      setLoading(false)
    }
  }

  const handleKey = (e) => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) handleSend()
  }

  const progress = Math.round(((questionNumber - 1) / TOTAL) * 100)

  // Écran d'analyse (après question 5)
  if (analyzing) {
    return (
      <div style={{ maxWidth: 640, margin: '60px auto', padding: '0 20px', textAlign: 'center' }}>
        <div className="animate-pulse" style={{ fontSize: 52, marginBottom: 16 }}>🔬</div>
        <h2 style={{ color: 'var(--blue-deep)', marginBottom: 8 }}>
          Analyse en cours…
        </h2>
        <p style={{ color: 'var(--gray-400)', fontSize: 14 }}>
          L'agent diagnostique génère la synthèse clinique préliminaire.
        </p>
      </div>
    )
  }

  return (
    <div style={{ maxWidth: 640, margin: '0 auto', padding: '24px 20px' }}>

      {/* Titre */}
      <div style={{ textAlign: 'center', marginBottom: 20 }}>
        <h2 style={{ fontSize: 20, fontWeight: 600, color: 'var(--blue-deep)' }}>
          Questions diagnostiques
        </h2>
        <p style={{ fontSize: 13, color: 'var(--gray-600)', marginTop: 4 }}>
          L'agent diagnostique collecte vos informations cliniques
        </p>
      </div>

      {/* Barre de progression */}
      <div style={{ marginBottom: 20 }}>
        <div style={{
          display: 'flex', justifyContent: 'space-between',
          fontSize: 12, color: 'var(--gray-400)', marginBottom: 6,
        }}>
          <span>Question {questionNumber} / {TOTAL}</span>
          <span>{progress}% complété</span>
        </div>
        <div style={{ background: 'var(--gray-200)', borderRadius: 4, height: 6 }}>
          <div style={{
            height: '100%', borderRadius: 4,
            background: 'linear-gradient(90deg, var(--blue-soft), var(--teal))',
            width: `${progress}%`, transition: 'width 0.4s ease',
          }} />
        </div>
      </div>

      {/* Historique */}
      {history.map((item, i) => (
        <div key={i} style={{ marginBottom: 16 }}>
          <div style={{
            background: 'var(--gray-100)', borderRadius: '12px 12px 12px 4px',
            padding: '10px 14px', fontSize: 14, marginBottom: 8,
            display: 'inline-block', maxWidth: '85%',
          }}>
            <span style={{ fontSize: 11, color: 'var(--blue-soft)', display: 'block', marginBottom: 3 }}>
              🤖 Agent — Q{i + 1}
            </span>
            {item.question}
          </div>
          <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
            <div style={{
              background: 'var(--blue-soft)', color: '#fff',
              borderRadius: '12px 12px 4px 12px',
              padding: '10px 14px', fontSize: 14, maxWidth: '85%',
            }}>
              <span style={{ fontSize: 11, opacity: 0.7, display: 'block', marginBottom: 3 }}>Vous</span>
              {item.answer}
            </div>
          </div>
        </div>
      ))}

      {/* Loading entre questions */}
      {loading && (
        <div style={{ textAlign: 'center', padding: '20px 0' }}>
          <div className="animate-pulse" style={{ fontSize: 28 }}>⏳</div>
          <p style={{ color: 'var(--gray-400)', fontSize: 13, marginTop: 8 }}>
            {history.length >= 5 ? "Génération de la synthèse clinique…" : "Traitement…"}
          </p>
        </div>
      )}

      {/* Question courante */}
      {!loading && currentQuestion && (
        <div className="card" style={{ border: '1.5px solid var(--blue-soft)' }}>
          <div style={{
            background: 'var(--gray-100)', borderRadius: 8,
            padding: '12px 16px', marginBottom: 14, fontSize: 15,
          }}>
            <span style={{ fontSize: 11, color: 'var(--blue-soft)', display: 'block', marginBottom: 4 }}>
              🤖 Question {questionNumber} / {TOTAL}
            </span>
            {currentQuestion}
          </div>

          <textarea
            rows={3}
            placeholder="Votre réponse… (Ctrl+Entrée pour envoyer)"
            value={answer}
            onChange={e => setAnswer(e.target.value)}
            onKeyDown={handleKey}
            autoFocus
          />

          {error && (
            <div style={{
              marginTop: 10, padding: '8px 12px',
              background: 'var(--coral-light)', color: '#991b1b',
              borderRadius: 6, fontSize: 13,
            }}>
              ⚠️ {error}
            </div>
          )}

          <div style={{ marginTop: 14, display: 'flex', justifyContent: 'flex-end' }}>
            <button
              className="btn btn-primary"
              onClick={handleSend}
              disabled={!answer.trim() || loading}
            >
              {questionNumber === TOTAL ? 'Terminer ✓' : 'Envoyer →'}
            </button>
          </div>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  )
}