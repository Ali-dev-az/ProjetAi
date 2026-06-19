"""
Client MCP — utilisé par les agents pour appeler les outils du MCP server
"""
import json
import subprocess
import asyncio
from pathlib import Path


class MCPClient:
    """Simple MCP client that calls the MCP server via subprocess."""

    def __init__(self):
        self.server_path = Path(__file__).parent.parent.parent.parent / "mcp_server" / "server.py"

    def call_tool(self, tool_name: str, arguments: dict = None) -> dict:
        """Call an MCP tool synchronously."""
        if arguments is None:
            arguments = {}
        try:
            result = asyncio.run(self._async_call(tool_name, arguments))
            return result
        except Exception as e:
            return {"error": str(e)}

    async def _async_call(self, tool_name: str, arguments: dict) -> dict:
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments,
            }
        }

        # For simplicity in this project, we call the MCP server tools directly
        # In production, use the MCP SDK client properly
        return await self._direct_call(tool_name, arguments)

    async def _direct_call(self, tool_name: str, arguments: dict) -> dict:
        """Direct call to MCP server logic (for testing without subprocess)."""
        from mcp_server.server import MEDICAL_QUESTIONS, INTERIM_CARE_PROTOCOLS

        if tool_name == "get_medical_questions":
            index = arguments.get("index")
            if index is not None:
                return {"question": MEDICAL_QUESTIONS[index], "index": index, "total": 5}
            return {"questions": MEDICAL_QUESTIONS, "total": 5}

        elif tool_name == "get_interim_care_protocol":
            protocol_type = arguments.get("protocol_type", "general")
            protocol = INTERIM_CARE_PROTOCOLS.get(protocol_type, INTERIM_CARE_PROTOCOLS["general"])
            return {
                "protocol_type": protocol_type,
                "recommendations": protocol,
                "disclaimer": "Ces recommandations ne remplacent pas l'avis d'un médecin."
            }

        elif tool_name == "get_report_template":
            return {
                "sections": [
                    "EN-TÊTE", "RÉSUMÉ PATIENT", "SYNTHÈSE CLINIQUE",
                    "RECOMMANDATIONS", "TRAITEMENT MÉDECIN", "CONCLUSION", "AVERTISSEMENT"
                ]
            }

        return {"error": f"Unknown tool: {tool_name}"}


# Singleton
mcp_client = MCPClient()