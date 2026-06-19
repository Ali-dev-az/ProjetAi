import axios from 'axios'

const http = axios.create({ baseURL: 'http://localhost:8000' })

const medicalApi = {

  startSession: () =>
    http.post('/sessions/start'),

  startConsultation: (sessionId, patientCase) =>
    http.post('/consultation/start', {
      session_id:           sessionId,
      patient_initial_case: patientCase,
    }),

  submitAnswer: (threadId, answer) =>
    http.post('/consultation/resume', {
      thread_id: threadId,
      answer,
    }),

  submitPhysicianReview: (threadId, treatment, notes = '') =>
    http.post('/consultation/physician-review', {
      thread_id:           threadId,
      physician_treatment: treatment,
      physician_notes:     notes,
    }),

  getConsultation: (threadId) =>
    http.get(`/consultation/${threadId}`),

  getReport: (threadId) =>
    http.get(`/consultation/${threadId}/report`),
}

export default medicalApi