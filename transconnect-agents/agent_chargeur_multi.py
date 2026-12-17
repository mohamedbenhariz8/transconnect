import argparse
import asyncio

from a2a.helpers import get_data_parts, get_message_text, new_data_message, new_text_message
from a2a.types import Role, TaskState

from agent_chargeur import devis_coherent, fermer, ouvrir_client, suivre


async def demander_devis(url: str, reference: str) -> dict:
    offre = {"nom": url, "client": None, "http": None, "statut": None, "devis": None, "motif": None}
    try:
        carte, offre["client"], offre["http"] = await ouvrir_client(url)
        offre["nom"] = carte.name
        statut = await suivre(offre["client"], new_data_message({"reference": reference}, role=Role.ROLE_USER), bavard=False)
    except (Exception, SystemExit) as erreur:
        if offre["client"]:
            await fermer(offre["client"], offre["http"])
            offre["client"] = None
        offre["motif"] = str(erreur) if isinstance(erreur, SystemExit) else f"injoignable ({erreur.__class__.__name__})"
        return offre
    if statut is None or statut.status.state != TaskState.TASK_STATE_INPUT_REQUIRED:
        await fermer(offre["client"], offre["http"])
        offre["client"] = None
        etat = TaskState.Name(statut.status.state) if statut else "sans reponse"
        offre["motif"] = f"{etat} : {get_message_text(statut.status.message, delimiter=' ')}" if statut else etat
        return offre
    offre["statut"] = statut
    devis = get_data_parts(statut.status.message.parts)[0]
    if devis_coherent(devis, reference):
        offre["devis"] = devis
    else:
        offre["motif"] = f"devis incoherent {devis}"
    return offre


async def repondre(offre: dict, decision: str) -> str:
    statut = offre["statut"]
    try:
        dernier = await suivre(offre["client"], new_text_message(decision, role=Role.ROLE_USER, task_id=statut.task_id, context_id=statut.context_id), bavard=False)
        return TaskState.Name(dernier.status.state) if dernier else "sans reponse"
    finally:
        await fermer(offre["client"], offre["http"])


async def main(reference: str, budget: float, urls: list[str]) -> None:
    offres = await asyncio.gather(*(demander_devis(url, reference) for url in urls))

    print(f"Appel d'offres pour {reference} (budget {budget} TND) :")
    for o in offres:
        if o["devis"]:
            print(f"  {o['nom']} : {o['devis']['prix_tnd']} TND en {int(o['devis']['delai_jours'])} jours")
        else:
            print(f"  {o['nom']} : ecarte, {o['motif']}")

    dans_budget = [o for o in offres if o["devis"] and o["devis"]["prix_tnd"] <= budget]
    retenu = min(dans_budget, key=lambda o: (o["devis"]["prix_tnd"], o["devis"]["delai_jours"]), default=None)

    a_repondre = [o for o in offres if o["client"]]
    decisions = ["oui" if o is retenu else "non" for o in a_repondre]
    etats = await asyncio.gather(*(repondre(o, d) for o, d in zip(a_repondre, decisions)))
    for o, d, etat in zip(a_repondre, decisions, etats):
        print(f"  {o['nom']} -> {d} : {etat}")

    print(f"Retenu : {retenu['nom']}" if retenu else "Retenu : aucun transporteur dans le budget")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Appel d'offres a plusieurs agents transporteurs (client A2A)")
    parser.add_argument("reference")
    parser.add_argument("--budget", type=float, required=True, help="Budget maximal en TND")
    parser.add_argument("--agents", nargs="+", required=True, help="Adresses des agents transporteurs")
    args = parser.parse_args()
    asyncio.run(main(args.reference, args.budget, args.agents))
