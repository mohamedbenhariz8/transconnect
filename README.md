# TransConnect

Plateforme qui met en relation des entreprises tunisiennes : les chargeurs publient des expeditions et les transporteurs proposent des offres.

## API REST

Toutes les routes sont sous `/api/`, elles sont generees par un `DefaultRouter` (la page `/api/` affiche la liste).

Les routes :
- `/api/expeditions/` : GET et POST
- `/api/expeditions/{id}/` : GET, PUT, PATCH et DELETE
- `/api/expeditions/{id}/offres/` : GET, les offres d'une expedition triees par prix puis par delai
- `/api/vehicules/` et `/api/vehicules/{id}/` : tout le CRUD
- `/api/offres/` et `/api/offres/{id}/` : tout le CRUD
- `/api/entreprises/` et `/api/entreprises/{id}/` : GET seulement (lecture seule)

Les listes sont paginees par 5 (`?page=2`), la reponse contient alors `count`, `next`, `previous` et `results`.

Filtres, recherche et tri :
- expeditions : filtres `statut`, `ville_depart`, `ville_arrivee`, `entreprise`, `date_souhaitee_after` et `date_souhaitee_before`. La recherche se fait dans la reference, la description et les villes. On peut trier par `date_souhaitee`, `poids_kg` ou `created_at`.
- vehicules : filtres `type_vehicule`, `disponible` et `entreprise`, recherche sur l'immatriculation, tri par `capacite_kg` ou `created_at`.
- offres : filtres `statut`, `expedition`, `entreprise` (le transporteur) et `vehicule`, pas de recherche, tri par `prix`, `delai_jours` ou `date_proposition`.
- entreprises : filtre `type_entreprise`, recherche sur la raison sociale et le matricule fiscal, tri par `raison_sociale` ou `created_at`.

L'API est protegee par JWT. On demande un token avec `POST /api/token/` (username et password) et on l'envoie dans l'en-tete `Authorization: Bearer <token>`. Dans le navigateur, si on est connecte sur le site, la Browsable API marche directement.

```bash
curl -X POST http://127.0.0.1:8000/api/token/ -H "Content-Type: application/json" -d '{"username": "mon_login", "password": "mon_mot_de_passe"}'
curl -i http://127.0.0.1:8000/api/expeditions/ -H "Authorization: Bearer <access>"
```

### Jeu de donnees

J'ai 9 expeditions (Sfax, Tunis, Sousse, Bizerte, Gabes, Nabeul...) dont une attribuee, 4 vehicules et 4 offres dont une acceptee.

Les chargeurs sont les entreprises 1 et 5, les transporteurs sont les entreprises 3, 4 et 8.

---

## Workshop DRF partie A

### A1.1 Les regles de mon modele Expedition

- le poids doit etre positif : c'est un validateur sur le champ
- l'entreprise doit etre de type chargeur : c'est dans `clean()`
- les villes de depart et d'arrivee doivent etre differentes : la regle n'existait pas
- la date souhaitee ne doit pas etre dans le passe : la regle n'existait pas non plus

Pour l'entreprise chargeur j'ai aussi un `limit_choices_to` sur la cle etrangere, et mon `save()` appelle `full_clean()` avant d'enregistrer.

Test dans le shell avec une entreprise transporteur, Sfax vers Sfax, un poids de -5 et une date en 2020 :

```
>>> e.full_clean(exclude=['reference'])
{'poids_kg': ['poids doit etre superieur a 0'],
 'entreprise': ['entreprise instance with id 3 is not a valid choice.',
                'une expedition ne peut etre cree que par une entreprise de type chargeur']}
```

Donc le modele verifie bien le poids et le type d'entreprise, mais il ne dit rien sur les villes et sur la date.

### A2 CRUD avec APIView puis ModelViewSet

J'ai fait les memes requetes sur `ExpeditionList` / `ExpeditionDetail` (APIView) puis sur `ExpeditionsViewSet`, et j obtiens exactement les memes codes :

1. GET /api/expeditions/ : 200 avec la liste
2. POST avec des donnees valides : 201, la reference est generee (`EXP-26-00012`)
3. POST avec un poids negatif : 400
4. GET /api/expeditions/{id}/ : 200
5. GET /api/expeditions/9999/ : 404
6. PUT avec toutes les donnees : 200
7. PUT avec des donnees incompletes : 400, "This field is required" sur chaque champ qui manque
8. PATCH avec juste la description : 200, la ville d'arrivee n'a pas change
9. DELETE : 204 sans corps
10. DELETE du meme id une deuxieme fois : 404

### A2.1 Est-ce que l'API appliquait les regles ?

J'ai teste des POST avec le serializer de depart (sans aucune validation) puis avec la version finale :

1. donnees valides : 201 avant et 201 apres
2. poids -5 : 400 avant et apres
3. poids 0 : 400 avant et apres
4. entreprise transporteur : avant c'etait 400 avec "Invalid pk "3" - object does not exist", apres c'est 400 avec "une expedition ne peut etre cree que par une entreprise de type chargeur"
5. meme ville au depart et a l'arrivee : avant c'etait 201, l'expedition etait enregistree alors qu'elle est fausse. Apres c'est 400 "la ville d'arrivee doit etre differente de la ville de depart"
6. date dans le passe : avant 201 aussi, apres 400 "la date souhaitee ne peut pas etre dans le passe"

Le poids etait deja bloque parce que c'est un validateur de champ et DRF le reprend tout seul.

Pour l'entreprise, le 400 venait du `limit_choices_to`. Ca bloquait mais avec un message qui ne veut rien dire pour l'utilisateur. J'ai mis le champ `entreprise` avec toutes les entreprises dans le serializer, comme ca c'est le `clean()` du modele qui repond avec son vrai message.

J'ai supprime les deux expeditions qui avaient ete enregistrees a tort (tests 5 et 6).

### Reponses aux questions

1. Combien de classes et de methodes ?

Avec APIView j'ai ecrit 2 classes et 7 methodes : `get` et `post` dans `ExpeditionList`, et `get_object`, `get`, `put`, `patch` et `delete` dans `ExpeditionDetail`.

Avec ModelViewSet j'ai ecrit 1 classe et aucune methode pour le CRUD, juste `queryset` et `serializer_class`. La seule methode c'est l'action `offres`, et ce n'est pas du CRUD.

Le ViewSet m'evite tout le code qui se repete : valider, enregistrer, renvoyer le bon code. Le router fait les URLs, et pour la pagination, les filtres et la recherche il suffit de quelques attributs.

2. Quand garder une APIView ou un @api_view ?

Quand ce n'est pas un CRUD sur un modele. Par exemple chez nous : accepter une offre (ca change l'offre, l'expedition et les autres offres en meme temps), des statistiques pour le tableau de bord, ou une recherche qui melange plusieurs tables. La je veux ecrire moi meme le verbe et le code de retour.

3. Pourquoi un PUT incomplet donne 400 et le meme PATCH donne 200 ?

PUT veut dire "je remplace toute la ressource", le serializer est appele sans `partial` donc tous les champs obligatoires doivent etre la.

PATCH appelle le serializer avec `partial=True` : seuls les champs envoyes sont verifies et modifies, les autres gardent leur valeur.

4. Ou est chaque regle maintenant, et pourquoi ?

- poids > 0 : dans le modele avec `validators=[MinValueValidator(Decimal("0.01"))]`. C'est une regle sur un seul champ, et l'admin, les formulaires et DRF la reprennent automatiquement.
- entreprise chargeur : dans le `clean()` du modele, le serializer l'appelle grace au `ModelCleanMixin`. C'est une regle metier sur une relation, je ne la recopie pas.
- villes differentes et date pas dans le passe : dans le serializer, ce sont des regles de saisie de l'API. Si je les mettais dans le modele, on ne pourrait plus modifier une vieille expedition depuis l'admin par exemple.

L'admin passe par un `ModelForm` qui appelle `full_clean()`, donc `clean()`. DRF n'utilise pas de formulaire : le serializer valide avec ses propres champs et n'appelle jamais `full_clean()`. C'est voulu par DRF, la validation doit se voir dans le serializer.

5. Pourquoi une exception dans save() donne 500 alors qu'une ValidationError du serializer donne 400 ?

`serializers.ValidationError` herite de `APIException`, donc DRF la reconnait et la transforme en reponse 400 avec les messages.

Une `ValidationError` de Django dans `save()` arrive apres la validation. DRF ne la connait pas (il gere seulement `APIException`, `Http404` et `PermissionDenied`), donc elle remonte comme une erreur non geree et ca fait un 500.

On l'a vu avec les offres : comme mon `save()` appelle `full_clean()`, toutes les offres invalides donnaient un 500 avant que j'ajoute le mixin.

6. Quel probleme pose le champ `entreprise` envoye par le client ?

N'importe qui peut creer une expedition au nom d'une autre entreprise, il suffit de changer l'id dans le JSON. Un chargeur pourrait publier pour un concurrent.

Il faudrait prendre l'entreprise de l'utilisateur connecte (`request.user.entreprise` dans `perform_create`) et mettre le champ en lecture seule. Ce sera pour le workshop sur la securite.

---

## Workshop DRF partie B

### B1 Filtres, recherche, tri et pagination sur Expedition

Dans `settings.py` j'ai mis les trois backends (`DjangoFilterBackend`, `SearchFilter`, `OrderingFilter`) par defaut pour toute l'API, avec `PageNumberPagination` et `PAGE_SIZE = 5`.

Le queryset est trie par `-created_at`, sinon les pages ne sont pas stables.

Ce que j'ai teste :
- `/api/expeditions/?page=2` : 200, count = 9, 4 resultats et `previous` pointe vers la page 1
- `?statut=publiee` : 8 resultats, l'expedition attribuee (Gabes vers Sfax) n'apparait pas
- `?ville_depart=Sfax&ville_arrivee=Tunis` : 1 resultat, Sfax vers Tunis 850 kg
- `?search=palette` : 2 resultats, "Palettes de carreaux..." et "Palettes de bouteilles..."
- `?ordering=-poids_kg` : du plus lourd au plus leger, 4000 puis 1200 puis 999.89 puis 850 puis 600
- `?statut=publiee&ville_depart=Sfax&search=palette&ordering=date_souhaitee` : 1 resultat, Sfax vers Tunis du 20/01/2027

Question d'observation :

`?ville_depart=Sfax` donne 1 resultat mais `?ville_depart=sfax` en donne 0. Par contre `?search=sfax` en donne 4 : Gabes vers Sfax, Sfax vers Tunis et les deux "tunis vers sfax" ecrites en minuscules.

C'est parce que ce n'est pas le meme type de recherche :
- `filterset_fields` fait un filtre exact (`ville_depart = 'sfax'`), qui respecte les majuscules et qui porte sur un seul champ
- `search_fields` fait une recherche partielle sans tenir compte des majuscules (`icontains`) dans tous les champs de la liste en meme temps, les deux villes comprises. C'est pour ca qu'il trouve aussi les expeditions qui arrivent a Sfax.

Bonus "cette semaine" :

J'ai remplace `filterset_fields` par la classe `ExpeditionFilter` (`ExpeditionsApp/filters.py`) avec un `DateFromToRangeFilter`. Par exemple `?ville_depart=Sfax&date_souhaitee_after=2027-01-18&date_souhaitee_before=2027-01-24` donne 1 resultat, l'expedition du 20/01/2027.

### B2 Vehicule, Entreprise et Offre

Le mixin `ModelCleanMixin` :

Au lieu de recopier trois fois le code qui appelle `clean()`, je l'ai mis dans `config/serializer_mixins.py`. Il fait une copie de l'instance avec les donnees recues, il appelle `clean()`, et il transforme la `ValidationError` de Django en erreur DRF, donc en 400.

Expedition, Vehicule et Offre l'utilisent. J'ai refait les tests de la partie A apres ce changement et j'ai les memes resultats.

a) Vehicule

- capacite_kg >= 100 (donc pas 0) : c'est un validateur du champ, DRF le reprend tout seul
- l'entreprise doit etre transporteur : c'est dans `clean()`, reutilise avec le mixin

b) Entreprise

Elle est en lecture seule (`ReadOnlyModelViewSet`). Une entreprise est creee a l'inscription sur le site avec son gerant, donc l'API ne doit pas permettre d'en creer, d'en supprimer ou de la rattacher a un autre compte.

J'ai aussi enleve `gerant` du serializer pour ne pas montrer le compte utilisateur.

Du coup les regles du matricule fiscal et de l'adresse ne sont jamais testees par l'API, alors je les ai verifiees dans le shell :

```
>>> Entreprise(raison_sociale='Sahel Transport', matricule_fiscal='1234567ABM000', type_entreprise='transporteur', adresse='Route de Gabes km 4, Sfax 3000').full_clean(exclude=['gerant'])
(aucune erreur)
>>> ... matricule_fiscal='123' ...
{'matricule_fiscal': ['Le format du matricule fiscale est invalide. Il doit etre au format 1234567/A/B/C/123 ou 1234567-A-B-C-123.']}
>>> ... adresse='Nabeul' ...
{'adresse': ['adresse doit contenir au moins 20 caracteres']}
```

c) Offre

`statut`, `created_at` et `updated_at` sont en lecture seule, une offre commence toujours en "proposee".

Ou sont les regles :
- prix > 0 et delai_jours >= 1 : validateurs des champs, rien a faire
- regles 1, 2, 3, 4, 6 et 7 (seul un transporteur fait une offre, le vehicule est a lui, l'expedition est publiee, pas deux offres proposees de la meme entreprise sur la meme expedition, pas de vehicule indisponible, le type de vehicule supporte le poids) : dans `clean()`, reprises avec le mixin. Pour la regle 4, le `.exclude(pk=self.pk)` marche aussi a la creation quand pk vaut None.
- regle 5, la cascade quand on accepte une offre : dans `save()` avec une transaction, rien a ecrire, je l'ai testee plus bas

Le champ `prix` est en `max_digits=10, decimal_places=2`, donc il n'accepte pas 3 decimales : un POST avec `"prix": "450.125"` donne 400 "Ensure that there are no more than 2 decimal places." Je n'ai pas change le champ, comme demande.

Mes tests :
1. GET /api/entreprises/?type_entreprise=transporteur : 200, les 3 transporteurs et pas de champ `gerant`
2. POST /api/entreprises/ : 405 "Method "POST" not allowed."
3. POST /api/vehicules/ avec capacite_kg = 0 : 400 "Ensure this value is greater than or equal to 100."
4. POST /api/vehicules/ avec une entreprise chargeur : 400 "le vehicule doit appartenir a une entreprise de type transporteur"
5. POST /api/offres/ avec prix = 0 puis delai_jours = 0 : 400 sur `prix` puis 400 sur `delai_jours`
6. POST /api/offres/ par une entreprise chargeur : 400 "une offre ne peut etre faite que par une entreprise de type transporteur"
7. POST /api/offres/ sur une expedition pas publiee : 400 "une offre ne peut etre faite que pour une expedition de statut publiee"
8. POST /api/offres/ avec le vehicule d'un autre puis avec un vehicule indisponible : 400 "le vehicule propose doit appartenir au meme transporteur" puis 400 "ce vehicule n'est pas disponible"
9. POST /api/offres/ avec une camionnette sur une expedition de 5000 kg : 400 "un vehicule de type Camionnette / utilitaire leger ne supporte pas plus de 1500 kg (expedition : 5000.00 kg)"
10. POST /api/offres/ valide : 201 et statut `proposee`, meme si j'envoie `"statut": "acceptee"` (c'est ignore)
11. deux POST identiques : 201 puis 400 "cette entreprise a deja une offre proposee sur cette expedition"
12. GET /api/expeditions/9/offres/ : 200, 390 TND puis 420 TND

Sans le mixin, les tests 4, 6, 7, 8, 9 et le deuxieme POST du test 11 donnaient un 500 : la regle etait bien dans `clean()` mais elle ne se declenchait qu'au `full_clean()` de `save()`.

La cascade (regle 5) :

J'ai accepte l'offre de 900 TND sur l'expedition Gabes vers Sfax (`EXP-26-00010`). L'expedition est passee en `attribuee` et elle n'apparait plus avec `?statut=publiee`.

Sur une copie de la base, avec deux offres sur la meme expedition, accepter celle a 390 TND a mis l'autre (420 TND) en `refusee`.

### B3 Verification finale

`python manage.py check` ne trouve aucune erreur, et un GET sur `/api/expeditions/`, `/api/vehicules/`, `/api/offres/` et `/api/entreprises/` donne 200 pour les quatre.
