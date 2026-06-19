from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from ..state import MedicalState

MEDICAL_QUESTIONS = [
    "Quels sont vos symptômes principaux et depuis combien de temps durent-ils ?",
    "Avez-vous de la fièvre, des frissons ou des sueurs nocturnes ?",
    "Avez-vous des douleurs ? Si oui, où sont-elles et quelle est leur intensité de 1 à 10 ?",
    "Avez-vous des antécédents médicaux importants ou prenez-vous des médicaments actuellement ?",
    "Avez-vous des difficultés respiratoires, des nausées, des vomissements ou d'autres symptômes associés ?",
]

SYNTHESIS_SYSTEM = """Tu es un agent d'analyse clinique préliminaire dans un système académique.
À partir des réponses du patient, tu produis une SYNTHÈSE CLINIQUE PRÉLIMINAIRE.

Règles :
- Utilise uniquement : "orientation clinique préliminaire", "synthèse clinique"
- Ne pose JAMAIS de diagnostic définitif
- Sois professionnel et prudent

Structure :
1. Résumé des symptômes
2. Orientations cliniques possibles (non définitives)
3. Facteurs d'attention (red flags éventuels)
"""

CARE_SYSTEM = """Tu génères des recommandations intermédiaires prudentes (4 à 6 points).
Format : liste à puces courtes.
Inclure : repos, hydratation, surveillance, consultation si aggravation.
"""


def diagnostic_agent_node(state: MedicalState) -> MedicalState:
    patient_answers = state.get("patient_answers", [])
    question_count  = state.get("question_count", 0)

    # Si les 5 réponses sont là → générer la synthèse
    if len(patient_answers) >= 5 and not state.get("diagnostic_summary"):
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

        answers_text = "\n".join([
            f"Q{i+1} : {qa['question']}\nRéponse : {qa['answer']}"
            for i, qa in enumerate(patient_answers)
        ])

        synthesis_response = llm.invoke([
            SystemMessage(content=SYNTHESIS_SYSTEM),
            HumanMessage(content=f"""
Cas initial : {state.get('patient_initial_case', '')}

Réponses aux questions :
{answers_text}

Produis la synthèse clinique préliminaire.
""")
        ])

        care_response = llm.invoke([
            SystemMessage(content=CARE_SYSTEM),
            HumanMessage(content=f"Synthèse : {synthesis_response.content}")
        ])

        return {
            "messages":         [AIMessage(content=f"✅ Synthèse établie.\n\n{synthesis_response.content}")],
            "diagnostic_summary": synthesis_response.content,
            "interim_care":       care_response.content,
        }

    # Sinon → retourner la question courante (ne devrait pas arriver via l'API)
    idx = min(question_count, 4)
    return {
        "messages": [AIMessage(content=MEDICAL_QUESTIONS[idx])],
    }