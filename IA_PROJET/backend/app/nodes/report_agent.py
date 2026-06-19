from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from datetime import datetime
from ..state import MedicalState

REPORT_SYSTEM = """Tu génères des rapports cliniques structurés dans un cadre académique.
Le rapport doit être professionnel, clair et inclure obligatoirement la mention :
"Ce système ne remplace pas une consultation médicale."

Structure du rapport :
1. En-tête (date, identifiant session)
2. Résumé du cas patient
3. Synthèse clinique préliminaire
4. Recommandations intermédiaires
5. Traitement et conduite à tenir (médecin traitant)
6. Conclusion
7. Avertissement légal

Utilise un format markdown structuré.
"""


def report_agent_node(state: MedicalState) -> MedicalState:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

    now = datetime.now().strftime("%d/%m/%Y à %H:%M")
    session_id = state.get("session_id", "N/A")

    report_prompt = f"""
Génère le rapport clinique final avec ces informations :

**Date :** {now}
**Session :** {session_id}

**Cas initial patient :** {state.get('patient_initial_case', 'Non renseigné')}

**Réponses patient :**
{_format_answers(state.get('patient_answers', []))}

**Synthèse clinique préliminaire :**
{state.get('diagnostic_summary', 'Non disponible')}

**Recommandations intermédiaires :**
{state.get('interim_care', 'Non disponible')}

**Traitement médecin traitant :**
{state.get('physician_treatment', 'Non renseigné')}

**Notes médecin :**
{state.get('physician_notes', 'Aucune')}

Génère le rapport complet et structuré maintenant.
"""

    response = llm.invoke([
        SystemMessage(content=REPORT_SYSTEM),
        HumanMessage(content=report_prompt)
    ])

    final_report = response.content

    # Ensure disclaimer is always present
    if "ne remplace pas une consultation médicale" not in final_report:
        final_report += "\n\n---\n⚠️ **Ce système ne remplace pas une consultation médicale.**"

    report_message = AIMessage(
        content=f"📋 Rapport final généré.\n\n{final_report}"
    )

    return {
        "messages": [report_message],
        "final_report": final_report,
    }


def _format_answers(answers: list) -> str:
    if not answers:
        return "Aucune réponse enregistrée"
    return "\n".join([
        f"Q{i+1}: {qa.get('question', '')}\n→ {qa.get('answer', '')}"
        for i, qa in enumerate(answers)
    ])