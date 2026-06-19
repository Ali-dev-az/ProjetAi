import { useState } from 'react'
import medicalApi from '../services/api'

const EXAMPLE_CASES = [
  { label: 'Syndrome respiratoire', text: 'Je tousse depuis 3 jours avec du mucus jaune, j\'ai de la fatigue et un léger essoufflement.' },
  { label: 'Cas avec red flags', text: 'Douleur thoracique intense depuis 2h irradiant dans le bras gauche, sueurs froides et nausées.' },
  { label: 'Cas bénin', text: 'Léger mal de tête depuis ce matin, je n\'ai pas bien dormi et je suis un peu fatigué.' },
]

export default function PatientCaseScreen({ onStart }) {
  const [patientCase, setPatientCase] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async () => {
    if (!patientCase.trim()) return
    setLoading(true)
    setError('')
    try {
      const sessionRes = await medicalApi.startSession()
      const sessionId = sessionRes.data.session_id
      const consultRes = await medicalApi.startConsultation(sessionId, patientCase)
      onStart({ threadId: sessionId, consultData: consultRes.data, patientCase })
    } catch (e) {
      setError('Erreur de connexion au serveur. Vérifiez que le backend est démarré.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ maxWidth: 680, margin: '0 auto', padding: '40px 20px' }}>
      {/* Header */}
      <div style={{ textAlign: 'center', marginBottom: 40 }}>
        <div style={{
          width: 64, height: 64, borderRadius: '50%',
          background: 'linear-gradient(135deg, #1a4a7a, #0d9488)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          margin: '0 auto 16px', fontSize: 28
        }}>🏥</div>
        <h1 style={{ fontSize: 26, fontWeight: 600, color: 'var(--blue-deep)', marginBottom: 8 }}>
          Orientation Clinique Préliminaire
        </h1>
        <p style={{ color: 'var(--gray-600)', fontSize: 14 }}>
          Système multi-agents académique — <strong>Ne remplace pas une consultation médicale</strong>
        </p>
      </div>

      {/* Step indicator */}
      <div className="step-indicator">
        {['Cas patient', 'Questions', 'Médecin', 'Rapport'].map((label, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'center', flex: i < 3 ? 1 : 'none' }}>
            <div style={{ textAlign: 'center' }}>
              <div className={`step-dot ${i === 0 ? 'active' : 'upcoming'}`}>{i + 1}</div>
              <div style={{ fontSize: 11, color: i === 0 ? 'var(--blue-soft)' : 'var(--gray-400)', marginTop: 4, whiteSpace: 'nowrap' }}>{label}</div>
            </div>
            {i < 3 && <div className="step-line" style={{ marginBottom: 18 }} />}
          </div>
        ))}
      </div>

      {/* Main card */}
      <div className="card animate-fade">
        <label style={{ display: 'block', fontWeight: 500, marginBottom: 8, color: 'var(--gray-800)' }}>
          Décrivez votre cas médical
        </label>
        <p style={{ fontSize: 13, color: 'var(--gray-600)', marginBottom: 12 }}>
          Décrivez vos symptômes principaux, leur durée et leur intensité.
        </p>
        <textarea
          rows={5}
          placeholder="Ex : Je ressens des douleurs à la gorge depuis 2 jours, avec de la fièvre à 38.5°C…"
          value={patientCase}
          onChange={e => setPatientCase(e.target.value)}
        />

        {/* Quick examples */}
        <div style={{ marginTop: 16, display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <span style={{ fontSize: 12, color: 'var(--gray-400)', alignSelf: 'center' }}>Exemples :</span>
          {EXAMPLE_CASES.map(ex => (
            <button
              key={ex.label}
              className="btn btn-outline"
              style={{ fontSize: 12, padding: '5px 12px' }}
              onClick={() => setPatientCase(ex.text)}
            >
              {ex.label}
            </button>
          ))}
        </div>

        {error && (
          <div style={{ marginTop: 16, padding: '10px 14px', background: 'var(--coral-light)', color: '#991b1b', borderRadius: 8, fontSize: 14 }}>
            ⚠️ {error}
          </div>
        )}

        <div style={{ marginTop: 24, display: 'flex', justifyContent: 'flex-end' }}>
          <button
            className="btn btn-primary"
            onClick={handleSubmit}
            disabled={!patientCase.trim() || loading}
            style={{ minWidth: 160 }}
          >
            {loading ? <span className="animate-pulse">⏳ Démarrage...</span> : '▶ Démarrer la consultation'}
          </button>
        </div>
      </div>

      {/* Disclaimer */}
      <div style={{ marginTop: 24, padding: '12px 16px', background: 'var(--amber-light)', borderRadius: 8, fontSize: 13, color: '#92400e', border: '1px solid #fde68a' }}>
        ⚠️ <strong>Avertissement :</strong> Ce système est un exercice pédagogique. Il ne fournit pas de diagnostic médical définitif et ne remplace pas une consultation avec un professionnel de santé.
      </div>
    </div>
  )
}