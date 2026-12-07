# Présenter avec le compte data scientist

[Accueil](../README.md) · [Déroulé complet](PRESENTER-OPENSHIFT-AI-3.5.md)

**Compte : `demo-user`.** Il travaille dans les projets partagés et utilise MaaS. Le compte `admin` prépare la plateforme. Ce sont deux connexions différentes, pas un bouton pour changer de vue.

## Se connecter

1. Ouvrir une **fenêtre privée** dans le navigateur, puis l'adresse OpenShift AI de la sandbox.
2. Se connecter avec **`demo-user`**. Le mot de passe créé par le kit se trouve dans **`maas/secrets/demo-user.password`**, dans le clone local utilisé pour cette sandbox.
3. Vérifier le compte dans le menu utilisateur avant le partage d'écran.

Si la console revient directement à `admin`, une session SSO est encore ouverte : utiliser une nouvelle fenêtre privée ou un profil de navigateur distinct. Ne pas changer les droits du compte `admin` pour simuler un utilisateur.

Le mot de passe reste local : il n'est pas dans GitHub. Si le compte existait avant le kit et que le fichier manque, utiliser ses identifiants existants ; le setup ne réinitialise pas son mot de passe.

## Le parcours à montrer

1. **Projects → Ventes du magasin.** « Mon projet regroupe les outils de mon travail. » Montrer **Connections → Données du magasin**, puis **Workbenches → Atelier de prévision** et le notebook `01_prevoir_les_ventes.ipynb`.
2. **Pipelines → Prévoir les ventes.** « Je peux automatiser et comparer mes calculs. » Retrouver les deux exécutions, avec et sans promotion.
3. **Deployments → Prévision des ventes.** « Mon modèle est utilisable par une application. » Dans l'atelier, ouvrir `03_utiliser_le_modele.ipynb` et comparer les deux scénarios.
4. **Gen AI studio → Playground → my-first-model.** « Le modèle de langage explique mes résultats. » Utiliser la [consigne du magasin](../generatif/README.md#consigne-prête-à-copier) avec le Llama existant.
5. **Gen AI studio → API keys.** « Je consomme une API avec ma propre clé et mon quota. » Créer une clé pour **`demo-quota`**, puis suivre la [fiche MaaS](../maas/FEUILLE-DEMO.md). La clé n'est affichée qu'à sa création ; la conserver localement. Une ancienne clé expirée doit être remplacée.

Les ventes utilisent un vrai modèle entraîné sur des données synthétiques. Le Playground utilise Llama. MaaS utilise un simulateur CPU distinct ; ses contrôles d'accès et ses quotas sont réels.

## Préparation par l'administrateur, une fois par sandbox

Après le setup des démos et la préparation du Playground, avec la connexion administrateur :

```bash
python3 scripts/preparer-vue-utilisateur.py \
  --project ventes-du-magasin \
  --project my-first-model
```

Si seul le parcours ventes est prêt, lancer `python3 scripts/preparer-vue-utilisateur.py` sans options. Remplacer les noms de projets si nécessaire. Le groupe `demo-team`, contenant `demo-user`, doit déjà exister : il est préparé par le module MaaS du setup.

La commande donne au groupe le rôle **Contributor (`edit`)**, uniquement dans les projets cités. Elle se relance sans dupliquer les liaisons de rôles. Elle ne crée ni compte, ni mot de passe, ni clé MaaS. Les droits MaaS déjà installés sont conservés : administration du seul projet `maas-demo` et découverte en lecture des services LLM. Ce compte n'est pas administrateur du cluster.

Le rôle Contributor permet de modifier les ressources du projet ; il ne s'agit pas d'une visite en lecture seule. La gestion des permissions des projets ventes et génératif reste à l'administrateur. La [documentation officielle 3.5 sur l'accès aux projets](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/managing-access-to-projects_projects) décrit les rôles Admin et Contributor.
