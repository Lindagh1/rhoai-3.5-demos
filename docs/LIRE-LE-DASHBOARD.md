# Lire le dashboard et montrer des appels

[Accueil](../README.md) · [Vue data scientist](VUE-DATA-SCIENTIST.md) · [Déroulé MaaS](../maas/FEUILLE-DEMO.md)

**Message à dire : « La plateforme permet de voir ce qui fonctionne, ce qui est consommé et ce qui est limité. »** Compter 3 minutes pour cette partie, avec quelques appels déjà effectués.

## Ce qui est fourni par OpenShift AI

Ouvrir **Observe & monitor → Dashboard** avec `admin` pour la vue globale.

- **Cluster** : santé de l'infrastructure et utilisation des ressources.
- **Models** : déploiements et performances des modèles accessibles, avec filtres par projet et modèle.
- **Usage** : suivi MaaS natif des tokens, appels et dépassements de quota.
- **LLM Traffic** : débit, erreurs et tokens pour les déploiements distribués **llm-d**.
- **LLM Utilization** : utilisation des ressources, notamment GPU, mémoire et files d'attente de ces déploiements.
- **LLM Performance** : temps de réponse, délai du premier token et cache de ces déploiements.

Ces écrans sont décrits dans la [documentation officielle 3.5 sur l'observabilité](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/managing_openshift_ai/managing-observability_managing-rhoai). Ils ne sont pas tous alimentés par notre simulateur CPU. Le Llama existant est servi séparément : sa présence ne garantit pas des métriques dans les onglets dédiés à llm-d.

**Deux rôles à montrer :** `admin` suit l'ensemble de la plateforme ; `demo-user` consomme l'API et travaille dans les projets partagés. La vue globale Cluster et notre onglet MaaS démo sont destinés à la présentation administrateur. Les utilisateurs disposent de la vue Models dans le périmètre de leurs droits.

## Ce que notre dépôt ajoute

Le kit active les composants de suivi et leur collecte. Il ajoute des PodMonitors et les droits nécessaires pour collecter les compteurs MaaS, puis un tableau Perses nommé **MaaS démo**. Son [fichier de configuration](../maas/manifests/observability/demo-dashboard.json) est dans le dépôt.

Pourquoi cet onglet ? Sur la version installée et vérifiée le 8 décembre 2026, le tableau natif Usage interroge notamment `authorized_hits_total` avec une dimension utilisateur. Les compteurs de notre service sont exposés sous les noms `authorized_hits`, `authorized_calls` et `limited_calls`, par souscription, sans dimension utilisateur. Notre tableau lit ces séries existantes. Il ne faut donc pas présenter un Usage natif vide comme une absence d'appels, ni promettre une ventilation par utilisateur avec ces seules métriques.

Dans **MaaS démo** :

- **Tokens consommés (quota normal)** : quantité comptabilisée pour `demo-quota`.
- **Appels autorisés (quota normal)** : demandes autorisées pour cette même souscription.
- **Appels refusés (petit quota)** : dépassements de la souscription de test `demo-low-quota`, visibles côté client en **HTTP 429**.
- **Tokens par souscription sur 5 minutes** : évolution estimée de la consommation sur une fenêtre glissante de cinq minutes, pour comparer les deux souscriptions.

Les trois nombres sont des **cumuls depuis le démarrage du service de comptage**, pas des totaux calculés sur la période choisie. Le sélecteur de période règle l'historique affiché. Après un redémarrage, ces cumuls repartent de zéro ; après un appel, laisser 30 à 60 secondes pour la collecte et actualiser. La courbe peut nécessiter deux collectes avant de montrer une variation.

**Réponses simulées, contrôle réel :** le simulateur CPU fournit le texte et son nombre de tokens. MaaS vérifie réellement la clé, applique le quota et compte l'usage. Le nom `facebook/opt-125m` affiché dans certaines légendes est l'identifiant annoncé par ce simulateur. Ce tableau ne prouve ni une génération GPU ni une facturation.

## Préparer puis montrer la consommation

1. Comme `demo-user`, créer deux clés dans **Gen AI studio → API keys** : une pour `demo-quota`, l'autre pour `demo-low-quota`. Si elles sont expirées, en créer de nouvelles. Les sauvegarder hors partage d'écran avec `make save-key` depuis le dossier `maas`.
2. Depuis le même dossier, lancer :

```bash
make traffic
make quota-test
make usage
```

`traffic` effectue cinq appels. `quota-test` utilise le petit quota jusqu'au premier refus, avec au plus cinq tentatives. `usage` lit les compteurs et nécessite la connexion administrateur. Les commandes d'appel utilisent les clés personnelles ; elles ne modifient pas les règles d'accès.

3. Comme `admin`, ouvrir **MaaS démo**, choisir **Last 30 minutes**, puis actualiser après la collecte. Pour faire apparaître une nouvelle variation, relancer `make traffic` après cette première collecte.
4. Montrer un **200**, un **429**, puis les nombres dans le tableau. Dire : « La clé donne accès, le quota protège le service et le suivi rend la consommation visible. »

**Zéro ou No data ?** Zéro signifie qu'aucun compteur n'est encore disponible alors que la collecte du service fonctionne. Si la série et une collecte saine sont absentes, le tableau garde **No data** : vérifier les services et la collecte avant de conclure à une consommation nulle. L'historique dépend aussi de la rétention configurée ; sélectionner sept jours ne recrée pas des mesures supprimées.
