from typing import Annotated
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field
from config.mcp import mcp
from config.mcp_auth import entreprise_courante
from config.mcp_utils import enregistrer
from ExpeditionsApp.models import expedition
from .serializers import OffreSerializer


@mcp.tool()
def proposer_offre(
    reference: Annotated[str, Field(description="Reference de l'expedition, ex. EXP-26-00001")],
    vehicule_id: Annotated[int, Field(description="Identifiant d'un de vos vehicules (voir mes_vehicules)")],
    prix_tnd: Annotated[float, Field(description="Prix propose en dinars tunisiens")],
    delai_jours: Annotated[int, Field(description="Delai de livraison en jours")],
) -> dict:
    """Propose une offre sur une expedition publiee, au nom de l'entreprise connectee."""
    entreprise = entreprise_courante('transporteur')
    exp = expedition.objects.filter(reference=reference).first()
    if exp is None:
        raise ToolError(f"Aucune expedition {reference}.")
    serializer = OffreSerializer(data={
        'expedition': exp.pk,
        'entreprise': entreprise.pk,
        'vehicule': vehicule_id,
        'prix': prix_tnd,
        'delai_jours': delai_jours,
    })
    return enregistrer(serializer)
