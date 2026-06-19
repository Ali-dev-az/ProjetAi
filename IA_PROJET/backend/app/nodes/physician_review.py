from langchain_core.messages import AIMessage
from ..state import MedicalState


def physician_review_node(state: MedicalState) -> MedicalState:
    """
    Human-in-the-Loop node.
    LangGraph interrompra ici automatiquement grâce à interrupt_before=["physician_review"].
    
    Quand l'API reçoit le traitement du médecin via /consultation/resume,
    le graphe reprend avec physician_treatment et physician_notes remplis dans l'état.
    
    Ce nœud signale simplement que la revue est attendue ou confirmée.
    """
    physician_treatment = state.get("physician_treatment", "")
    physician_notes = state.get("physician_notes", "")

    if physician_treatment:
        # Resume after physician input
        confirmation = AIMessage(
            content=f"👨‍⚕️ Revue médecin enregistrée.\n\n"
                    f"**Traitement proposé :** {physician_treatment}\n\n"
                    f"**Notes :** {physician_notes or 'Aucune note supplémentaire'}"
        )
        return {"messages": [confirmation]}
    else:
        # First time: signal we're waiting
        waiting_msg = AIMessage(
            content="⏳ En attente de la revue du médecin traitant..."
        )
        return {"messages": [waiting_msg]}