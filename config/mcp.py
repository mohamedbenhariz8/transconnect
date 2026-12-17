from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer
from config.mcp_auth import JWTTokenVerifier

mcp = MCPServer(
    'TransConnect',
    instructions="Serveur MCP de la plateforme TransConnect (fret routier en Tunisie).",
    token_verifier=JWTTokenVerifier(),
    auth=AuthSettings(
        issuer_url='http://127.0.0.1:8000',
        resource_server_url='http://127.0.0.1:8000/mcp',
        validate_token_resource=False,
    ),
)

import EntreprisesApp.mcp_tools
import ExpeditionsApp.mcp_tools
import VehiculesApp.mcp_tools
import OffresApp.mcp_tools
