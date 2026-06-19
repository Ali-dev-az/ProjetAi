import { useState } from 'react'
import './index.css'
import PatientCaseScreen     from './pages/PatientCaseScreen'
import QAScreen              from './pages/QAScreen'
import PhysicianReviewScreen from './pages/PhysicianReviewScreen'
import ReportScreen          from './pages/ReportScreen'

const SCREENS = {
  PATIENT_CASE:     'patient_case',
  QA:               'qa',
  PHYSICIAN_REVIEW: 'physician_review',
  REPORT:           'report',
}

const STEPS = ['Cas patient', 'Questions', 'Médecin', 'Rapport']
const STEP_INDEX = {
  patient_case:     0,
  qa:               1,
  physician_review: 2,
  report:           3,
}

export default function App() {
  const [screen, setScreen] = useState(SCREENS.PATIENT_CASE)
  const [sessionData, setSessionData] = useState({
    threadId:          null,
    patientCase:       '',
    firstQuestion:     '',
    diagnosticSummary: '',
    interimCare:       '',
    finalReport:       '',
  })

  const handleStart = ({ threadId, consultData, patientCase }) => {
    if (consultData.status === 'waiting_physician') {
      setSessionData(prev => ({
        ...prev,
        threadId,
        patientCase,
        diagnosticSummary: consultData.diagnostic_summary || '',
        interimCare:       consultData.interim_care || '',
      }))
      setScreen(SCREENS.PHYSICIAN_REVIEW)
    } else {
      setSessionData(prev => ({
        ...prev,
        threadId,
        patientCase,
        firstQuestion: consultData.current_question || '',
      }))
      setScreen(SCREENS.QA)
    }
  }

  const handleQAComplete = ({ status, diagnosticSummary, interimCare }) => {
    if (status === 'waiting_physician') {
      setSessionData(prev => ({ ...prev, diagnosticSummary, interimCare }))
      setScreen(SCREENS.PHYSICIAN_REVIEW)
    }
  }

  const handlePhysicianComplete = ({ finalReport }) => {
    setSessionData(prev => ({ ...prev, finalReport }))
    setScreen(SCREENS.REPORT)
  }

  const handleRestart = () => {
    setSessionData({
      threadId: null, patientCase: '', firstQuestion: '',
      diagnosticSummary: '', interimCare: '', finalReport: '',
    })
    setScreen(SCREENS.PATIENT_CASE)
  }

  const stepIndex = STEP_INDEX[screen]

  return (
    <div style={{ minHeight: '100vh', paddingBottom: 60 }}>

      {/* Navbar */}
      <nav style={{
        background: 'var(--blue-deep)', color: '#fff',
        padding: '12px 24px', display: 'flex',
        alignItems: 'center', justifyContent: 'space-between', marginBottom: 8,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <span style={{ fontSize: 20 }}>🏥</span>
          <span style={{ fontWeight: 600, fontSize: 16 }}>MedAgent</span>
          <span style={{ opacity: 0.5, fontSize: 13, marginLeft: 4 }}>
            Système multi-agents médical — Académique
          </span>
        </div>
        {sessionData.threadId && (
          <span style={{ fontSize: 11, opacity: 0.6, fontFamily: 'DM Mono, monospace' }}>
            Session: {sessionData.threadId.slice(0, 8)}…
          </span>
        )}
      </nav>

      {/* Stepper */}
      <div style={{ maxWidth: 640, margin: '16px auto 0', padding: '0 20px' }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', marginBottom: 28 }}>
          {STEPS.map((label, i) => (
            <div key={i} style={{
              display: 'flex', alignItems: 'center',
              flex: i < STEPS.length - 1 ? 1 : 'none',
            }}>
              <div style={{ textAlign: 'center' }}>
                <div style={{
                  width: 32, height: 32, borderRadius: '50%',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: 13, fontWeight: 600,
                  background: i < stepIndex ? 'var(--teal)'
                            : i === stepIndex ? 'var(--blue-soft)'
                            : 'var(--gray-200)',
                  color: i <= stepIndex ? '#fff' : 'var(--gray-400)',
                }}>
                  {i < stepIndex ? '✓' : i + 1}
                </div>
                <div style={{
                  fontSize: 11, marginTop: 4, whiteSpace: 'nowrap',
                  color: i < stepIndex ? 'var(--teal)'
                       : i === stepIndex ? 'var(--blue-soft)'
                       : 'var(--gray-400)',
                }}>
                  {label}
                </div>
              </div>
              {i < STEPS.length - 1 && (
                <div style={{
                  flex: 1, height: 2, margin: '0 6px', marginBottom: 18,
                  background: i < stepIndex ? 'var(--teal)' : 'var(--gray-200)',
                }} />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Écrans */}
      {screen === SCREENS.PATIENT_CASE && (
        <PatientCaseScreen onStart={handleStart} />
      )}

      {screen === SCREENS.QA && (
        <QAScreen
          threadId={sessionData.threadId}
          firstQuestion={sessionData.firstQuestion}
          onComplete={handleQAComplete}
        />
      )}

      {screen === SCREENS.PHYSICIAN_REVIEW && (
        <PhysicianReviewScreen
          threadId={sessionData.threadId}
          diagnosticSummary={sessionData.diagnosticSummary}
          interimCare={sessionData.interimCare}
          onComplete={handlePhysicianComplete}
        />
      )}

      {screen === SCREENS.REPORT && (
        <ReportScreen
          threadId={sessionData.threadId}
          initialReport={sessionData.finalReport}
          onRestart={handleRestart}
        />
      )}
    </div>
  )
}