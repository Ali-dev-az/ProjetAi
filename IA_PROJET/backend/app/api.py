"""
API FastAPI — Système multi-agents médical académique
"""
import uuid
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

load_dotenv()

from .graph import medical_graph
from .nodes.diagnostic_agent import MEDICAL_QUESTIONS

app = FastAPI(
    title="Système Multi-Agents Médical",
    description="API académique. Ce système ne remplace pas une consultation médicale.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Schemas ───────────────────────────────────────────────────────────────────

class StartConsultationRequest(BaseModel):
    session_id: str
    patient_initial_case: str

class PatientAnswerRequest(BaseModel):
    thread_id: str
    answer: str

class PhysicianReviewRequest(BaseModel):
    thread_id: str
    physician_treatment: str
    physician_notes: Optional[str] = ""

# ── Helpers ───────────────────────────────────────────────────────────────────

def run_graph(config: dict, recursion_limit: int = 15):
    """Lance le graphe avec une limite de récursion fixe."""
    cfg = {**config, "recursion_limit": recursion_limit}
    return list(medical_graph.stream(None, cfg, stream_mode="values"))

# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "disclaimer": "Ce système ne remplace pas une consultation médicale."}


@app.post("/sessions/start")
async def start_session():
    session_id = str(uuid.uuid4())
    return {"session_id": session_id, "message": "Session créée."}


@app.post("/consultation/start")
async def start_consultation(request: StartConsultationRequest):
    """
    Initialise l'état et retourne la première question.
    Ne lance PAS le graphe pour éviter les boucles.
    """
    thread_id = request.session_id
    config    = {"configurable": {"thread_id": thread_id}}

    medical_graph.update_state(config, {
        "patient_initial_case": request.patient_initial_case,
        "question_count":       0,
        "patient_answers":      [],
        "session_id":           thread_id,
        "messages":             [HumanMessage(content=request.patient_initial_case)],
    })

    return {
        "thread_id":        thread_id,
        "status":           "in_progress",
        "current_question": MEDICAL_QUESTIONS[0],
        "question_number":  1,
        "message":          "Consultation démarrée.",
    }


@app.post("/consultation/resume")
async def resume_consultation(request: PatientAnswerRequest):
    """
    Questions 1-4 : sauvegarde la réponse et retourne la suivante (pas de graphe).
    Question 5    : sauvegarde et lance le graphe pour générer la synthèse.
    """
    thread_id = request.thread_id
    config    = {"configurable": {"thread_id": thread_id}}

    snapshot = medical_graph.get_state(config)
    if not snapshot or not snapshot.values:
        raise HTTPException(status_code=404, detail="Session introuvable.")

    cur             = snapshot.values
    question_count  = cur.get("question_count", 0)
    patient_answers = cur.get("patient_answers", [])

    if question_count >= 5:
        raise HTTPException(status_code=400, detail="Toutes les questions ont été posées.")

    # Enregistrer la réponse
    question_asked = MEDICAL_QUESTIONS[question_count]
    new_answers    = patient_answers + [{"question": question_asked, "answer": request.answer}]
    new_count      = question_count + 1

    medical_graph.update_state(config, {
        "question_count":  new_count,
        "patient_answers": new_answers,
        "messages":        [HumanMessage(content=request.answer)],
    })

    # Questions 1-4 : retourner la suivante sans lancer le graphe
    if new_count < 5:
        return {
            "thread_id":        thread_id,
            "status":           "in_progress",
            "current_question": MEDICAL_QUESTIONS[new_count],
            "question_number":  new_count + 1,
            "message":          f"Question {new_count + 1} sur 5.",
        }

    # Question 5 répondue : lancer la synthèse via le graphe
    medical_graph.update_state(config, {"next": "diagnostic_agent"})

    try:
        run_graph(config, recursion_limit=15)
        snapshot2 = medical_graph.get_state(config)
        cur2      = snapshot2.values

        return {
            "thread_id":          thread_id,
            "status":             "waiting_physician",
            "diagnostic_summary": cur2.get("diagnostic_summary", ""),
            "interim_care":       cur2.get("interim_care", ""),
            "message":            "Synthèse générée. En attente du médecin.",
        }

    except Exception as e:
        print(f"Erreur synthèse: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la synthèse : {str(e)}")


@app.post("/consultation/physician-review")
async def physician_review(request: PhysicianReviewRequest):
    """Reçoit la revue médecin et génère le rapport final."""
    thread_id = request.thread_id
    config    = {"configurable": {"thread_id": thread_id}}

    snapshot = medical_graph.get_state(config)
    if not snapshot or not snapshot.values:
        raise HTTPException(status_code=404, detail="Session introuvable.")

    medical_graph.update_state(config, {
        "physician_treatment": request.physician_treatment,
        "physician_notes":     request.physician_notes or "",
        "next":                "report_agent",
    })

    try:
        run_graph(config, recursion_limit=15)
        snapshot2    = medical_graph.get_state(config)
        final_report = snapshot2.values.get("final_report", "")

        if final_report:
            return {
                "thread_id":    thread_id,
                "status":       "completed",
                "final_report": final_report,
                "message":      "Rapport généré.",
            }
        else:
            raise HTTPException(status_code=500, detail="Rapport non généré.")

    except HTTPException:
        raise
    except Exception as e:
        print(f"Erreur rapport: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur rapport : {str(e)}")


@app.get("/consultation/{thread_id}")
async def get_consultation(thread_id: str):
    config   = {"configurable": {"thread_id": thread_id}}
    snapshot = medical_graph.get_state(config)

    if not snapshot or not snapshot.values:
        raise HTTPException(status_code=404, detail="Session introuvable.")

    cur = snapshot.values

    if cur.get("final_report"):
        status = "completed"
    elif cur.get("diagnostic_summary") and not cur.get("physician_treatment"):
        status = "waiting_physician"
    elif cur.get("question_count", 0) >= 5:
        status = "analyzing"
    else:
        status = "in_progress"

    return {
        "thread_id":           thread_id,
        "status":              status,
        "question_count":      cur.get("question_count", 0),
        "patient_answers":     cur.get("patient_answers", []),
        "diagnostic_summary":  cur.get("diagnostic_summary"),
        "interim_care":        cur.get("interim_care"),
        "physician_treatment": cur.get("physician_treatment"),
        "final_report":        cur.get("final_report"),
    }


@app.get("/consultation/{thread_id}/report")
async def get_report(thread_id: str):
    config   = {"configurable": {"thread_id": thread_id}}
    snapshot = medical_graph.get_state(config)

    if not snapshot or not snapshot.values:
        raise HTTPException(status_code=404, detail="Session introuvable.")

    final_report = snapshot.values.get("final_report")
    if not final_report:
        raise HTTPException(status_code=404, detail="Rapport pas encore généré.")

    return {
        "thread_id":    thread_id,
        "final_report": final_report,
        "disclaimer":   "Ce système ne remplace pas une consultation médicale.",
    }