## Reponses aux questions

1. Pourquoi l'agent transporteur ne recoit jamais le mot de passe de l'entreprise ?

Le mot de passe sert une seule fois pour avoir le jeton refresh, et c'est ce jeton qu'on donne a l agent. Le jeton expire et il permet seulement d'appeler TransConnect au nom de l entreprise si quelqu un vole l agent, il n a pas le mot de passe du compte et c est Django qui decide ce que le jeton a le droit de faire.

2. Que se passe-t-il si on redemarre l'agent transporteur pendant qu'une tache est en input-required ?

La tache est perdue. Quand le chargeur repond "oui", il recoit l'erreur Task ... not found Les taches sont dans un InMemoryTaskStore et les devis dans le dictionnaire devis_en_attente, donc tout est en memoire et disparait quand le programme s'arrete.

3. Quelle partie du code changer pour qu'un LLM comprenne une demande en texte libre ? Le protocole A2A changerait-il ?

Il faut changer seulement la fonction lire_reference on demande au LLM de trouver la reference. Le protocole A2A ne change pas, l'agent accepte deja du texte .

4. Dans quel etat finit la tache si Django est arrete au moment du depot de l'offre ?

la tache finit en `TASK_STATE_FAILED` avec le message "TransConnect est injoignable, reessayez plus tard." et aucune offre n'est creee.

## Reponses aux questions partie 2

1. Pourquoi la carte d'agent doit-elle rester accessible sans cle ?

Parce que c est avec la carte qu un autre agent decouvre le notre il lit ce que l agent sait faire, son adresse et quelle authentification il demande. Si la carte demandait la cle personne ne pourrait savoir qu il faut une cle. En plus la carte ne contient rien de secret.

2. La cle partagee identifie-t-elle le chargeur ? Que faudrait-il pour savoir quel chargeur a demande quel devis ?

Non c est la meme cle pour tous les partenaires donc l agent sait seulement que c est un partenaire mais pas lequel. Il faudrait une cle differente pour chaque chargeur, ou mieux un vrai systeme comme OAuth avec un jeton qui contient l identite du chargeur, et apres on garde le chargeur dans chaque tache.

3. Pourquoi le middleware verifie-t-il la cle avant le SDK, plutot que dans execute() ?

Le middleware bloque la requete tout de suite avant que le SDK la lise, donc une requete sans cle ne cree aucune tache et n appelle pas TransConnect. Dans execute() la tache serait deja creee et ca protegerait seulement execute() et pas les autres methodes du protocole (lire une tache, l annuler...). Avec le middleware c est un seul controle pour tout /a2a.
