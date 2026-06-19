from ..state import MedicalState


def supervisor_node(state: MedicalState) -> MedicalState:
    """Routage logique sans LLM — instantané."""
    diagnostic_summary  = state.get("diagnostic_summary", "")
    physician_treatment = state.get("physician_treatment", "")
    final_report        = state.get("final_report", "")
    patient_answers     = state.get("patient_answers", [])

    if final_report:
        next_step = "FINISH"
    elif physician_treatment and diagnostic_summary:
        next_step = "report_agent"
    elif diagnostic_summary and not physician_treatment:
        next_step = "physician_review"
    elif len(patient_answers) >= 5 and not diagnostic_summary:
        next_step = "diagnostic_agent"
    else:
        next_step = "FINISH"

    return {"next": next_step}