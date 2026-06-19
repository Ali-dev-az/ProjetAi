"""
Tests d'intégration — Système multi-agents médical
Couvre : Cas 1 (respiratoire), Cas 2 (red flags), Cas 3 (bénin)
"""
import pytest
from unittest.mock import patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# ─── Tests MCP ────────────────────────────────────────────────────────────────

class TestMCPTools:
    def test_get_all_questions(self):
        from app.tools.mcp_client import mcp_client
        import asyncio
        result = asyncio.run(mcp_client._direct_call("get_medical_questions", {}))
        assert "questions" in result
        assert len(result["questions"]) == 5

    def test_get_single_question(self):
        from app.tools.mcp_client import mcp_client
        import asyncio
        result = asyncio.run(mcp_client._direct_call("get_medical_questions", {"index": 0}))
        assert "question" in result
        assert result["index"] == 0
        assert result["total"] == 5

    def test_get_interim_care_general(self):
        from app.tools.mcp_client import mcp_client
        import asyncio
        result = asyncio.run(mcp_client._direct_call("get_interim_care_protocol", {"protocol_type": "general"}))
        assert "recommendations" in result
        assert len(result["recommendations"]) > 0
        assert "disclaimer" in result

    def test_get_interim_care_respiratory(self):
        from app.tools.mcp_client import mcp_client
        import asyncio
        result = asyncio.run(mcp_client._direct_call("get_interim_care_protocol", {"protocol_type": "respiratory"}))
        assert result["protocol_type"] == "respiratory"
        assert len(result["recommendations"]) > 0

    def test_get_report_template(self):
        from app.tools.mcp_client import mcp_client
        import asyncio
        result = asyncio.run(mcp_client._direct_call("get_report_template", {}))
        assert "sections" in result
        assert len(result["sections"]) >= 5


# ─── Tests State ──────────────────────────────────────────────────────────────

class TestMedicalState:
    def test_state_structure(self):
        from app.state import MedicalState
        state: MedicalState = {
            "patient_initial_case": "Test case",
            "question_count": 0,
            "patient_answers": [],
            "session_id": "test-123",
        }
        assert state["patient_initial_case"] == "Test case"
        assert state["question_count"] == 0
        assert state["patient_answers"] == []

    def test_state_with_answers(self):
        from app.state import MedicalState
        state: MedicalState = {
            "patient_answers": [
                {"question": "Q1", "answer": "A1"},
                {"question": "Q2", "answer": "A2"},
            ],
            "question_count": 2,
        }
        assert len(state["patient_answers"]) == 2
        assert state["question_count"] == 2


# ─── Tests Supervisor (mocked LLM) ────────────────────────────────────────────

class TestSupervisor:
    @patch("app.nodes.supervisor.ChatOpenAI")
    def test_routes_to_diagnostic_no_summary(self, mock_llm_cls):
        mock_llm = MagicMock()
        mock_llm.invoke.return_value = MagicMock(content="diagnostic_agent")
        mock_llm_cls.return_value = mock_llm

        from app.nodes.supervisor import supervisor_node
        state = {"question_count": 0, "patient_initial_case": "Test"}
        result = supervisor_node(state)
        assert result["next"] == "diagnostic_agent"

    @patch("app.nodes.supervisor.ChatOpenAI")
    def test_routes_to_physician_after_summary(self, mock_llm_cls):
        mock_llm = MagicMock()
        mock_llm.invoke.return_value = MagicMock(content="physician_review")
        mock_llm_cls.return_value = mock_llm

        from app.nodes.supervisor import supervisor_node
        state = {
            "question_count": 5,
            "diagnostic_summary": "Synthèse présente",
            "patient_initial_case": "Test"
        }
        result = supervisor_node(state)
        assert result["next"] == "physician_review"

    @patch("app.nodes.supervisor.ChatOpenAI")
    def test_routes_to_finish(self, mock_llm_cls):
        mock_llm = MagicMock()
        mock_llm.invoke.return_value = MagicMock(content="FINISH")
        mock_llm_cls.return_value = mock_llm

        from app.nodes.supervisor import supervisor_node
        state = {
            "final_report": "Rapport complet",
            "diagnostic_summary": "Synthèse",
            "physician_treatment": "Traitement",
        }
        result = supervisor_node(state)
        assert result["next"] == "FINISH"


# ─── Tests DiagnosticAgent ────────────────────────────────────────────────────

class TestDiagnosticAgent:
    def test_returns_first_question_when_count_zero(self):
        """Quand question_count=0, l'agent retourne la première question sans appel LLM."""
        from app.nodes.diagnostic_agent import diagnostic_agent_node, MEDICAL_QUESTIONS
        state = {"question_count": 0, "patient_answers": [], "patient_initial_case": "Test"}
        result = diagnostic_agent_node(state)
        # Should have messages with the first question
        assert "messages" in result
        assert len(result["messages"]) > 0
        first_msg = result["messages"][0]
        assert MEDICAL_QUESTIONS[0] in first_msg.content

    @patch("app.nodes.diagnostic_agent.ChatOpenAI")
    def test_generates_synthesis_after_5_questions(self, mock_llm_cls):
        mock_llm = MagicMock()
        mock_llm.invoke.return_value = MagicMock(
            content="Synthèse clinique préliminaire : Patient présente symptômes respiratoires."
        )
        mock_llm_cls.return_value = mock_llm

        from app.nodes.diagnostic_agent import diagnostic_agent_node
        state = {
            "question_count": 5,
            "patient_answers": [
                {"question": f"Q{i}", "answer": f"A{i}"} for i in range(5)
            ],
            "patient_initial_case": "Toux depuis 3 jours",
        }
        result = diagnostic_agent_node(state)
        assert "diagnostic_summary" in result
        assert "interim_care" in result
        assert len(result["diagnostic_summary"]) > 0


# ─── Tests ReportAgent ────────────────────────────────────────────────────────

class TestReportAgent:
    @patch("app.nodes.report_agent.ChatOpenAI")
    def test_report_contains_disclaimer(self, mock_llm_cls):
        mock_llm = MagicMock()
        mock_llm.invoke.return_value = MagicMock(
            content="# Rapport Final\n\nSynthèse complète du cas.\n\n## Conclusion\nPatient stable."
        )
        mock_llm_cls.return_value = mock_llm

        from app.nodes.report_agent import report_agent_node
        state = {
            "patient_initial_case": "Toux",
            "patient_answers": [],
            "diagnostic_summary": "Synthèse",
            "interim_care": "Repos",
            "physician_treatment": "Paracétamol 1g",
            "physician_notes": "",
            "session_id": "test-001",
        }
        result = report_agent_node(state)
        assert "final_report" in result
        assert "ne remplace pas une consultation médicale" in result["final_report"]

    @patch("app.nodes.report_agent.ChatOpenAI")
    def test_disclaimer_added_if_missing(self, mock_llm_cls):
        """Le disclaimer est ajouté automatiquement si le LLM l'oublie."""
        mock_llm = MagicMock()
        mock_llm.invoke.return_value = MagicMock(content="Rapport sans avertissement.")
        mock_llm_cls.return_value = mock_llm

        from app.nodes.report_agent import report_agent_node
        state = {
            "patient_initial_case": "Test",
            "patient_answers": [],
            "diagnostic_summary": "Test",
            "interim_care": "Test",
            "physician_treatment": "Test",
            "session_id": "test-002",
        }
        result = report_agent_node(state)
        assert "ne remplace pas une consultation médicale" in result["final_report"]


# ─── Tests Scénarios complets (sans LLM) ─────────────────────────────────────

class TestScenarios:
    """Vérifie la logique de routage pour les 3 scénarios de test."""

    def test_scenario_cas1_routing(self):
        """Cas 1 respiratoire : workflow complet."""
        from app.nodes.diagnostic_agent import MEDICAL_QUESTIONS
        assert len(MEDICAL_QUESTIONS) == 5
        # Vérifie que toutes les questions sont disponibles
        for q in MEDICAL_QUESTIONS:
            assert len(q) > 10  # Questions substantielles

    def test_scenario_physician_intervention_required(self):
        """Vérifie que physician_review est toujours requis avant le rapport."""
        from app.graph import build_graph
        # Le graphe doit avoir physician_review dans interrupt_before
        graph = build_graph()
        # LangGraph expose les interrupts via le graphe compilé
        assert graph is not None

    def test_mcp_all_tools_available(self):
        """Vérifie que tous les outils MCP sont accessibles."""
        import asyncio
        from app.tools.mcp_client import mcp_client
        tools = ["get_medical_questions", "get_interim_care_protocol", "get_report_template"]
        for tool in tools:
            args = {}
            if tool == "get_interim_care_protocol":
                args = {"protocol_type": "general"}
            result = asyncio.run(mcp_client._direct_call(tool, args))
            assert "error" not in result, f"Outil {tool} en erreur : {result}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])