"""
MCP Server — Outils médicaux pour les agents LangGraph
Expose: get_medical_questions, get_interim_care_protocol, get_report_template
"""
import json
import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

app = Server("medical-tools-mcp")

MEDICAL_QUESTIONS = [
    "Quels sont vos symptômes principaux et depuis combien de temps durent-ils ?",
    "Avez-vous de la fièvre, des frissons ou des sueurs nocturnes ?",
    "Avez-vous des douleurs ? Si oui, où et comment les décririez-vous (intensité de 1 à 10) ?",
    "Avez-vous des antécédents médicaux importants ou prenez-vous des médicaments actuellement ?",
    "Avez-vous des difficultés respiratoires, des nausées, des vomissements ou d'autres symptômes associés ?",
]

INTERIM_CARE_PROTOCOLS = {
    "general": [
        "Repos suffisant (7-9h de sommeil)",
        "Hydratation abondante (1,5 à 2L d'eau par jour)",
        "Surveillance de l'évolution des symptômes",
        "Consultation rapide si aggravation ou apparition de nouveaux symptômes",
        "Éviter l'automédication sans avis médical",
    ],
    "respiratory": [
        "Position semi-assise pour faciliter la respiration",
        "Aération régulière de la pièce",
        "Humidification de l'air ambiant",
        "Éviter les environnements fumigènes",
        "Consultation urgente si dyspnée sévère ou SpO2 < 95%",
    ],
    "fever": [
        "Antipyrétiques selon prescription médicale",
        "Hydratation renforcée",
        "Surveillance de la température toutes les 4h",
        "Consultation si fièvre > 39°C persistante ou > 38.5°C chez l'enfant",
        "Ne pas couvrir excessivement",
    ],
}


@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_medical_questions",
            description="Retourne la liste des 5 questions cliniques standardisées à poser au patient",
            inputSchema={
                "type": "object",
                "properties": {
                    "index": {
                        "type": "integer",
                        "description": "Index de la question (0-4). Si absent, retourne toutes les questions.",
                        "minimum": 0,
                        "maximum": 4,
                    }
                },
            }
        ),
        types.Tool(
            name="get_interim_care_protocol",
            description="Retourne le protocole de soins intermédiaires selon le type de cas",
            inputSchema={
                "type": "object",
                "properties": {
                    "protocol_type": {
                        "type": "string",
                        "enum": ["general", "respiratory", "fever"],
                        "description": "Type de protocole de soins intermédiaires",
                    }
                },
                "required": ["protocol_type"],
            }
        ),
        types.Tool(
            name="get_report_template",
            description="Retourne le template structuré pour le rapport clinique final",
            inputSchema={
                "type": "object",
                "properties": {},
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "get_medical_questions":
        index = arguments.get("index")
        if index is not None:
            result = {"question": MEDICAL_QUESTIONS[index], "index": index, "total": 5}
        else:
            result = {"questions": MEDICAL_QUESTIONS, "total": 5}
        return [types.TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]

    elif name == "get_interim_care_protocol":
        protocol_type = arguments.get("protocol_type", "general")
        protocol = INTERIM_CARE_PROTOCOLS.get(protocol_type, INTERIM_CARE_PROTOCOLS["general"])
        result = {
            "protocol_type": protocol_type,
            "recommendations": protocol,
            "disclaimer": "Ces recommandations sont intermédiaires et ne remplacent pas l'avis d'un médecin."
        }
        return [types.TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]

    elif name == "get_report_template":
        template = {
            "sections": [
                "EN-TÊTE (date, session ID)",
                "RÉSUMÉ DU CAS PATIENT",
                "SYNTHÈSE CLINIQUE PRÉLIMINAIRE",
                "RECOMMANDATIONS INTERMÉDIAIRES",
                "TRAITEMENT ET CONDUITE À TENIR (médecin traitant)",
                "CONCLUSION",
                "AVERTISSEMENT : Ce système ne remplace pas une consultation médicale.",
            ]
        }
        return [types.TextContent(type="text", text=json.dumps(template, ensure_ascii=False))]

    return [types.TextContent(type="text", text=json.dumps({"error": f"Outil inconnu: {name}"}))]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())