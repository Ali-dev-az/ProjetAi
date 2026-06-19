import { useState } from 'react'
import ReactMarkdown from 'react-markdown'
import medicalApi from '../services/api'

export default function PhysicianReviewScreen({ threadId, diagnosticSummary, interimCare, onComplete }) {
  const [treatment, setTreatment] = useState('')
  const [notes, setNotes] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async () => {
    if (!treatment.trim()) return
    setLoading(true)
    setError('')
    try {
      const res = await medicalApi.submitPhysicianReview(threadId, treatment, notes)
      onComplete({ finalReport: res.data.final_report })
    } catch (e) {
      setError('Erreur lors de l\'envoi de la revue médicale.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ maxWidth: 760, margin: '0 auto', padding: '40px 20px' }}>
      {/* Header */}
      <div style={{ textAlign: 'center', marginBottom: 32 }}>
        <div style={{
          display: 'inline-flex', alignItems: 'center', gap: 10,
          background: 'var(--amber-light)', color: '#92400e',
          padding: '8px 20px', borderRadius: 20, fontSize: 14, fontWeight: 500,
          marginBottom: 16
        }}>
          🛑 Interruption — Revue Médecin Requise
        </div>
        <h2 style={{ fontSize: 22, fontWeight: 600, color: 'var(--blue-deep)' }}>
          Validation du médecin traitant
        </h2>
        <p style={{ color: 'var(--gray-600)', fontSize: 14, marginTop: 4 }}>
          Human-in-the-Loop — Le médecin examine la synthèse et valide le traitement
        </p>
      </div>

      {/* Step indicator */}
      <div className="step-indicator">
        {['Cas patient', 'Questions', 'Médecin', 'Rapport'].map((label, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'center', flex: i < 3 ? 1 : 'none' }}>
            <div style={{ textAlign: 'center' }}>
              <div className={`step-dot ${i < 2 ? 'done' : i === 2 ? 'active' : 'upcoming'}`}>
                {i < 2 ? '✓' : i + 1}
              </div>
              <div style={{ fontSize: 11, color: i === 2 ? 'var(--blue-soft)' : i < 2 ? 'var(--teal)' : 'var(--gray-400)', marginTop: 4, whiteSpace: 'nowrap' }}>{label}</div>
            </div>
            {i < 3 && <div className={`step-line ${i < 2 ? 'done' : ''}`} style={{ marginBottom: 18 }} />}
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 24 }}>
        {/* Diagnostic Summary */}
        <div className="card" style={{ borderLeft: '4px solid var(--blue-soft)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 14 }}>
            <span style={{ fontSize: 18 }}>🔬</span>
            <h3 style={{ fontSize: 15, fontWeight: 600, color: 'var(--blue-deep)' }}>
              Synthèse clinique préliminaire
            </h3>
          </div>
          <div style={{ fontSize: 13.5, color: 'var(--gray-700)', lineHeight: 1.7, maxHeight: 260, overflowY: 'auto' }}>
            <ReactMarkdown>{diagnosticSummary || '*Non disponible*'}</ReactMarkdown>
          </div>
        </div>

        {/* Interim Care */}
        <div className="card" style={{ borderLeft: '4px solid var(--teal)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 14 }}>
            <span style={{ fontSize: 18 }}>💊</span>
            <h3 style={{ fontSize: 15, fontWeight: 600, color: 'var(--blue-deep)' }}>
              Recommandations intermédiaires
            </h3>
          </div>
          <div style={{ fontSize: 13.5, color: 'var(--gray-700)', lineHeight: 1.7, maxHeight: 260, overflowY: 'auto' }}>
            <ReactMarkdown>{interimCare || '*Non disponible*'}</ReactMarkdown>
          </div>
          <div style={{ marginTop: 12, padding: '8px 10px', background: 'var(--amber-light)', borderRadius: 6, fontSize: 12, color: '#92400e' }}>
            ⚠️ Recommandations préliminaires — Validation médicale requise
          </div>
        </div>
      </div>

      {/* Physician Input */}
      <div className="card animate-fade" style={{ border: '2px solid var(--amber)', borderRadius: 12 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 20 }}>
          <div style={{
            width: 40, height: 40, borderRadius: '50%',
            background: 'linear-gradient(135deg, #1a4a7a, #0d9488)',
            display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 18
          }}>👨‍⚕️</div>
          <div>
            <h3 style={{ fontSize: 16, fontWeight: 600, color: 'var(--blue-deep)' }}>
              Espace médecin traitant
            </h3>
            <p style={{ fontSize: 13, color: 'var(--gray-400)' }}>Saisissez le traitement et la conduite à tenir</p>
          </div>
        </div>

        <div style={{ marginBottom: 16 }}>
          <label style={{ display: 'block', fontWeight: 500, fontSize: 14, marginBottom: 6, color: 'var(--gray-800)' }}>
            Traitement proposé / Conduite à tenir *
          </label>
          <textarea
            rows={4}
            placeholder="Ex : Prescription d'antibiotiques (amoxicilline 1g x2/j, 7 jours), repos 48h, contrôle dans 5 jours…"
            value={treatment}
            onChange={e => setTreatment(e.target.value)}
          />
        </div>

        <div style={{ marginBottom: 20 }}>
          <label style={{ display: 'block', fontWeight: 500, fontSize: 14, marginBottom: 6, color: 'var(--gray-800)' }}>
            Notes complémentaires (optionnel)
          </label>
          <textarea
            rows={2}
            placeholder="Observations, recommandations supplémentaires, suivi…"
            value={notes}
            onChange={e => setNotes(e.target.value)}
          />
        </div>

        {error && (
          <div style={{ marginBottom: 16, padding: '10px 14px', background: 'var(--coral-light)', color: '#991b1b', borderRadius: 8, fontSize: 14 }}>
            ⚠️ {error}
          </div>
        )}

        <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
          <button
            className="btn btn-teal"
            onClick={handleSubmit}
            disabled={!treatment.trim() || loading}
            style={{ minWidth: 200 }}
          >
            {loading
              ? <span className="animate-pulse">⏳ Génération du rapport…</span>
              : '✅ Valider et générer le rapport'}
          </button>
        </div>
      </div>
    </div>
  )
}