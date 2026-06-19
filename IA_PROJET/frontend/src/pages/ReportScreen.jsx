import { useState, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'
import medicalApi from '../services/api'

export default function ReportScreen({ threadId, initialReport, onRestart }) {
  const [report, setReport] = useState(initialReport || '')
  const [loading, setLoading] = useState(!initialReport)
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    if (!initialReport && threadId) {
      const fetchReport = async () => {
        try {
          // Poll until report is ready
          let attempts = 0
          while (attempts < 10) {
            const res = await medicalApi.getReport(threadId)
            if (res.data.final_report) {
              setReport(res.data.final_report)
              setLoading(false)
              return
            }
            await new Promise(r => setTimeout(r, 2000))
            attempts++
          }
          setLoading(false)
        } catch {
          setLoading(false)
        }
      }
      fetchReport()
    }
  }, [threadId, initialReport])

  const handleCopy = () => {
    navigator.clipboard.writeText(report)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handlePrint = () => window.print()

  if (loading) {
    return (
      <div style={{ maxWidth: 680, margin: '0 auto', padding: '80px 20px', textAlign: 'center' }}>
        <div className="animate-pulse" style={{ fontSize: 48, marginBottom: 16 }}>📋</div>
        <h2 style={{ color: 'var(--blue-deep)', marginBottom: 8 }}>Génération du rapport final…</h2>
        <p style={{ color: 'var(--gray-400)' }}>L'agent de rapport synthétise toutes les informations.</p>
      </div>
    )
  }

  return (
    <div style={{ maxWidth: 760, margin: '0 auto', padding: '40px 20px' }}>
      {/* Header */}
      <div style={{ textAlign: 'center', marginBottom: 32 }}>
        <div style={{
          display: 'inline-flex', alignItems: 'center', gap: 8,
          background: 'var(--green-light)', color: '#065f46',
          padding: '8px 20px', borderRadius: 20, fontSize: 14, fontWeight: 500,
          marginBottom: 16
        }}>
          ✅ Consultation complétée
        </div>
        <h2 style={{ fontSize: 22, fontWeight: 600, color: 'var(--blue-deep)' }}>
          Rapport clinique final
        </h2>
      </div>

      {/* Step indicator — all done */}
      <div className="step-indicator">
        {['Cas patient', 'Questions', 'Médecin', 'Rapport'].map((label, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'center', flex: i < 3 ? 1 : 'none' }}>
            <div style={{ textAlign: 'center' }}>
              <div className="step-dot done">✓</div>
              <div style={{ fontSize: 11, color: 'var(--teal)', marginTop: 4, whiteSpace: 'nowrap' }}>{label}</div>
            </div>
            {i < 3 && <div className="step-line done" style={{ marginBottom: 18 }} />}
          </div>
        ))}
      </div>

      {/* Actions */}
      <div style={{ display: 'flex', gap: 10, marginBottom: 20, justifyContent: 'flex-end' }}>
        <button className="btn btn-outline" onClick={handleCopy} style={{ fontSize: 13 }}>
          {copied ? '✅ Copié !' : '📋 Copier'}
        </button>
        <button className="btn btn-outline" onClick={handlePrint} style={{ fontSize: 13 }}>
          🖨️ Imprimer
        </button>
      </div>

      {/* Report content */}
      <div className="card animate-fade" style={{ borderLeft: '4px solid var(--teal)' }}>
        <div style={{
          fontSize: 14, color: 'var(--gray-700)', lineHeight: 1.8,
        }} className="markdown-report">
          <ReactMarkdown
            components={{
              h1: ({children}) => <h1 style={{fontSize:20,fontWeight:600,color:'var(--blue-deep)',marginBottom:12,marginTop:20}}>{children}</h1>,
              h2: ({children}) => <h2 style={{fontSize:17,fontWeight:600,color:'var(--blue-mid)',marginBottom:10,marginTop:18,borderBottom:'1px solid var(--gray-200)',paddingBottom:6}}>{children}</h2>,
              h3: ({children}) => <h3 style={{fontSize:15,fontWeight:600,color:'var(--gray-800)',marginBottom:8,marginTop:14}}>{children}</h3>,
              p:  ({children}) => <p style={{marginBottom:12}}>{children}</p>,
              ul: ({children}) => <ul style={{paddingLeft:20,marginBottom:12}}>{children}</ul>,
              li: ({children}) => <li style={{marginBottom:4}}>{children}</li>,
              strong: ({children}) => <strong style={{color:'var(--blue-deep)'}}>{children}</strong>,
              hr: () => <hr style={{border:'none',borderTop:'1px solid var(--gray-200)',margin:'16px 0'}} />,
            }}
          >
            {report}
          </ReactMarkdown>
        </div>
      </div>

      {/* Disclaimer box */}
      <div style={{ marginTop: 20, padding: '16px 20px', background: 'var(--coral-light)', borderRadius: 10, border: '1.5px solid #fca5a5' }}>
        <div style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
          <span style={{ fontSize: 20 }}>⚠️</span>
          <div>
            <strong style={{ color: '#991b1b', fontSize: 14 }}>Avertissement obligatoire</strong>
            <p style={{ fontSize: 13, color: '#7f1d1d', marginTop: 4 }}>
              Ce système ne remplace pas une consultation médicale. Les informations produites sont à titre académique uniquement. Consultez un professionnel de santé qualifié pour tout problème médical.
            </p>
          </div>
        </div>
      </div>

      {/* New consultation */}
      <div style={{ marginTop: 28, textAlign: 'center' }}>
        <button className="btn btn-primary" onClick={onRestart}>
          ➕ Nouvelle consultation
        </button>
      </div>
    </div>
  )
}