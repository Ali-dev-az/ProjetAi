from typing import Annotated, Optional
from typing_extensions import TypedDict, Literal
from langgraph.graph.message import add_messages


class MedicalState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    next: Literal[
        "diagnostic_agent",
        "physician_review",
        "report_agent",
        "FINISH"
    ]
    # Patient info
    patient_initial_case: str
    question_count: int
    patient_answers: list[dict]  # [{question, answer}]

    # Clinical outputs
    interim_care: str
    diagnostic_summary: str

    # Physician
    physician_treatment: str
    physician_notes: str

    # Final
    final_report: str
    session_id: str