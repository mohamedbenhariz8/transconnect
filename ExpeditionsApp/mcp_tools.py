from datetime import date
from typing import Annotated
from mcp.server.mcpserver.exceptions import ResourceNotFoundError
from mcp.types import ToolAnnotations
from pydantic import Field
from config.mcp import mcp
from .models import expedition
from .serializers import ExpeditionsSerializer


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def rechercher_expeditions(
    ville_depart: Annotated[str | None, Field(description="Ville de depart, ex. Sfax")] = None,
    ville_arrivee: Annotated[str | None, Field(description="Ville d'arrivee, ex. Tunis")] = None,
    date_min: Annotated[date | None, Field(description="Date souhaitee au plus tot (AAAA-MM-JJ)")] = None,
    date_max: Annotated[date | None, Field(description="Date souhaitee au plus tard (AAAA-MM-JJ)")] = None,
    poids_max_kg: Annotated[float | None, Field(description="Poids maximal transportable, en kg", gt=0)] = None,
) -> list[dict]:
    """Recherche les expeditions publiees sur TransConnect (au plus 20, triees par date souhaitee).

    Tous les filtres sont optionnels et se combinent (ET logique).
    """
    qs = expedition.objects.filter(statut='publiee').order_by('date_souhaitee')
    if ville_depart:
        qs = qs.filter(ville_depart__iexact=ville_depart)
    if ville_arrivee:
        qs = qs.filter(ville_arrivee__iexact=ville_arrivee)
    if date_min:
        qs = qs.filter(date_souhaitee__gte=date_min)
    if date_max:
        qs = qs.filter(date_souhaitee__lte=date_max)
    if poids_max_kg is not None:
        qs = qs.filter(poids_kg__lte=poids_max_kg)
    return ExpeditionsSerializer(qs[:20], many=True).data


@mcp.resource('transconnect://expeditions/{reference}', mime_type='application/json')
def fiche_expedition(reference: str) -> dict:
    """Fiche d'une expedition publiee, avec le nombre d'offres deja recues."""
    exp = expedition.objects.filter(reference=reference, statut='publiee').first()
    if exp is None:
        raise ResourceNotFoundError(f"Aucune expedition publiee {reference}.")
    data = ExpeditionsSerializer(exp).data
    data['nombre_offres'] = exp.offres.count()
    return data


@mcp.prompt(title="Trajets compatibles avec mon vehicule")
def trajets_compatibles(ville_depart: str, immatriculation: str) -> str:
    """Prepare la demande du transporteur decrite dans l'etude de cas."""
    return (
        f"Je suis transporteur sur TransConnect. Trouve-moi les expeditions au depart de "
        f"{ville_depart} cette semaine, compatibles avec mon vehicule {immatriculation}. "
        f"Utilise mes_vehicules pour connaitre sa capacite, puis rechercher_expeditions. "
        f"Presente les resultats dans un tableau (reference, trajet, poids, date) "
        f"et ne propose aucune offre sans ma confirmation."
    )
