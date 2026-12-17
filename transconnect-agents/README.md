## Reponses aux questions

1. Pourquoi l'agent transporteur ne recoit jamais le mot de passe de l'entreprise ?

Le mot de passe sert une seule fois pour avoir le jeton refresh, et c'est ce jeton qu'on donne a l agent. Le jeton expire et il permet seulement d'appeler TransConnect au nom de l entreprise si quelqu un vole l agent, il n a pas le mot de passe du compte et c est Django qui decide ce que le jeton a le droit de faire.

2. Que se passe-t-il si on redemarre l'agent transporteur pendant qu'une tache est en input-required ?

La tache est perdue. Quand le chargeur repond "oui", il recoit l'erreur Task ... not found Les taches sont dans un InMemoryTaskStore et les devis dans le dictionnaire devis_en_attente, donc tout est en memoire et disparait quand le programme s'arrete.

3. Quelle partie du code changer pour qu'un LLM comprenne une demande en texte libre ? Le protocole A2A changerait-il ?

Il faut changer seulement la fonction lire_reference on demande au LLM de trouver la reference. Le protocole A2A ne change pas, l'agent accepte deja du texte .

4. Dans quel etat finit la tache si Django est arrete au moment du depot de l'offre ?

la tache finit en `TASK_STATE_FAILED` avec le message "TransConnect est injoignable, reessayez plus tard." et aucune offre n'est creee.
