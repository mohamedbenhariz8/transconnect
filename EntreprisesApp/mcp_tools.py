from config.mcp import mcp
from config.mcp_auth import entreprise_courante


@mcp.resource('transconnect://entreprises/moi', mime_type='application/json')
def mon_entreprise() -> dict:
    """Entreprise de l'utilisateur connecte : raison sociale et type."""
    entreprise = entreprise_courante()
    return {'raison_sociale': entreprise.raison_sociale, 'type': entreprise.type_entreprise}
