# Validation du kit

Vérifications réalisées les 17 et 18 novembre 2026 sur **OpenShift AI 3.5.3 / OpenShift 4.20.46**.

## Installation des ventes dans un projet neuf

La commande `./setup.sh --demo ventes --project ventes-test-installation --avec-exemples` a préparé un projet inexistant au départ :

- stockage S4, volume persistant et bucket S3 ;
- connexion **Données du magasin**, reconnue par OpenShift AI et attachée à l’atelier et au déploiement ;
- workbench **Atelier de prévision**, image Data Science CPU 3.5 découverte dans le cluster ;
- notebooks et données copiés dans le dossier `demo-ventes` ;
- serveur de pipelines Ready, définition **Prévoir les ventes**, expérience **Ventes du magasin** ;
- deux exécutions SUCCEEDED, avec et sans promotion ;
- export ONNX, modèle OpenVINO Ready et requête API depuis le workbench.

Pour 24 °C un samedi : **217 glaces avec promotion**, **172 sans promotion**. Ces résultats proviennent de l’inférence réelle, sur un modèle entraîné avec les données synthétiques du dépôt.

## Réexécution complète

La commande `./setup.sh --project ventes-test-installation --avec-exemples` a ensuite été exécutée avec les deux modules. Une comparaison avant/après a confirmé :

- mêmes UID et compteurs de redémarrage des pods actifs dans le projet ventes, le projet MaaS, l’infrastructure MaaS et le projet du modèle Llama existant ;
- mêmes UID des volumes et secrets ; mêmes empreintes des valeurs des secrets, sans publier les valeurs ;
- mêmes identifiants de pipeline, version, expérience et deux exécutions ;
- API prédictive toujours fonctionnelle ;
- ressources MaaS et observabilité prêtes ; aucune interruption du modèle GPU Llama.

Le test a permis de corriger deux points : le nom du composant 3.5 est `aipipelines`, et l’image du workbench peut être convertie par OpenShift vers son empreinte de plateforme. Le setup préserve cette référence équivalente au lieu de provoquer un redémarrage.

## Fonctions validées avant l’assemblage du dépôt

La répétition initiale des ventes a également validé la lecture/écriture S3, le formulaire ipywidgets, l’export sur 42 journées et la collecte des métriques OpenVINO par Prometheus. La MAE mesurée était d’environ **7,05 glaces/jour**, contre **26,23** pour la moyenne historique ; l’écart maximal introduit par l’export ONNX était inférieur à **0,00002 glace**.

La répétition MaaS en simulation CPU a validé les appels autorisés **HTTP 200**, le refus d’accès **403**, le dépassement de quota **429** et les compteurs d’usage. Ces tests nécessitent les clés personnelles créées dans le dashboard ; le setup ne les crée pas à la place de l’utilisateur. Le test de refus restaure la policy après modification temporaire ; il ne faut pas le lancer pendant une autre modification de gouvernance.

## Contrôles locaux et GitHub

Les cinq tests initiaux couvrent la préservation des champs injectés par les webhooks, la stabilité des secrets, la protection contre une modification concurrente et la réutilisation des pipelines/exécutions, y compris après un échec et avec plusieurs pages de résultats. Deux tests ajoutés le 30 novembre vérifient la réutilisation du Playground et la conservation d’une configuration utilisant un autre modèle.

Les contrôles vérifient également la syntaxe Python/Bash, la lecture JSON/YAML, les notebooks sans sorties et les motifs de secrets. Avant publication, les fichiers sélectionnés et le texte du PDF ont été comparés aux identifiants privés connus de la préparation : aucune correspondance. Les journaux bruts et fichiers d’accès sont exclus du dépôt.

Après réorganisation des guides, un contrôle supplémentaire vérifie les chemins et ancres des liens Markdown internes dans GitHub Actions. Les liens externes restent des références documentaires, non testées par ce contrôle. Les chemins des scripts d’installation, manifestes et notebooks ont été conservés ; cette réorganisation n’a pas relancé de déploiement sur le cluster.

## Limites de cette validation

Lors de la validation initiale des 17 et 18 novembre, l’installation prédictive a été testée dans **un projet neuf sur le cluster disponible** et MaaS réappliqué sur sa plateforme déjà installée. Le test du 30 novembre ci-dessous complète cette validation sur une nouvelle sandbox. Les catalogues, certificats, registres, capacités et fournisseur d’identité peuvent toujours demander un ajustement sur une autre cible.

La cible attend OpenShift AI 3.5 déjà installé, une StorageClass par défaut et le profil matériel `default-profile`. Les scripts MaaS utilisent les noms standards `default-dsc` et `default-dsci`. Les images et les adresses de la cible sont découvertes au lancement.

Le script ne présente pas la simulation MaaS comme une véritable génération LLM. Le service prédictif reste interne, sans authentification supplémentaire dans ce projet de démonstration. S4 et le dimensionnement ne constituent pas une architecture de production.

## Nouvelle sandbox — 30 novembre 2026

**Cible : OpenShift AI 3.5.4 / OpenShift 4.20.46.** OpenShift AI et un Llama actif sur l’unique GPU étaient présents. Les ressources des démos ventes et MaaS ont été créées depuis le dépôt ; le Llama a été conservé.

Le premier lancement s’est arrêté car le Cluster Observability Operator a dépassé le délai initial de trois minutes, puis est devenu prêt. L’attente des opérateurs de suivi et de leur initialisation est désormais bornée à dix minutes. La même commande a ensuite repris l’installation avec succès.

Résultats observés :

- **Ventes :** projet, connexion S3, workbench, serveur de pipelines et service OpenVINO prêts. Les 9 cellules de code du notebook 01 et les 5 du notebook 03 ont été exécutées sans erreur dans le workbench. Les résultats ont été conservés dans les notebooks du cluster ; les sources Git restent sans sorties.
- **Prédiction :** appel réel depuis l’atelier, **217 glaces avec promotion**, **172 sans promotion**. Les deux exécutions de pipeline sont **SUCCEEDED**.
- **Génératif :** Playground créé via l’API du dashboard pour le Llama existant. Le prompt du guide a reçu une réponse **HTTP 201** de l’API du dashboard, contenant correctement les deux quantités. La formulation reste à relire. La commande séparée `generatif/preparer.py` retrouve le Playground sans remplacer sa configuration.
- **MaaS :** connexion OAuth réelle avec `demo-user`, deux clés créées pour ses souscriptions et conservées uniquement localement, avec une durée de 24 heures. Appel autorisé **200**, retrait temporaire des droits **403**, droits restaurés **200**, petit quota **429**. La vérification complète de gouvernance a réussi.
- **Suivi :** tableau Perses installé, compteurs d’appels et de tokens collectés. Le service MaaS reste un simulateur CPU ; ces réponses ne proviennent pas de Llama.

La préparation complète a ensuite été relancée avec `--avec-exemples`, suivie de la commande du Playground. Les instantanés avant/après confirment les mêmes UID et compteurs de redémarrage des pods, les mêmes volumes et empreintes de secrets dans les projets ventes, MaaS, Llama et l’infrastructure MaaS. Les identifiants du pipeline, de sa version, de l’expérience et des deux exécutions sont restés identiques. Llama conserve aussi le pod et les compteurs de redémarrage observés avant toute installation.

Cette validation porte sur les services et leurs API, l’exécution des notebooks et les pipelines. Elle ne constitue pas une répétition visuelle de tous les écrans du dashboard. Le script principal ne déploie toujours pas de LLM sur GPU ; `generatif/preparer.py` prépare uniquement le Playground autour d’un modèle déjà prêt.

## Compte data scientist — 7 décembre 2026

Le compte existant `demo-user` a été connecté réellement via OAuth. Le script `scripts/preparer-vue-utilisateur.py` partage les projets ventes et génératif avec son groupe `demo-team`, au niveau Contributor (`edit`). Une seconde exécution indique les deux liaisons de rôles inchangées.

Avec le jeton personnel de ce compte, les vérifications ont confirmé :

- accès aux trois projets `ventes-du-magasin`, `my-first-model` et `maas-demo` ;
- accès en lecture et modification aux workbenches du projet ventes ; page JupyterLab obtenue avec son jeton : **HTTP 200** ;
- liste des deux exécutions prédictives : **HTTP 200**, toutes deux **SUCCEEDED** ;
- Playground **Ready**, modèles accessibles **HTTP 200**, nouvelle réponse générée **HTTP 201** ;
- accès aux souscriptions MaaS `demo-quota` et `demo-low-quota`, au modèle simulé et à la configuration des clés : **HTTP 200** ;
- refus des droits d'administration globale, de lecture des secrets `openshift-config` et de modification des permissions du projet ventes.

Les clés MaaS du 30 novembre avaient expiré : aucune nouvelle clé n'a été créée lors de cette vérification. Le compte peut en créer depuis la console. Le navigateur ouvert conservait la session SSO administrateur ; la [fiche utilisateur](VUE-DATA-SCIENTIST.md) prévoit donc une fenêtre privée pour la connexion de présentation. Les contrôles ci-dessus utilisent l'identité réelle `demo-user` via les API, sans prétendre avoir répété visuellement tout son parcours.

## Consommation visible — 8 décembre 2026

Le service Limitador avait été recréé et n'exposait plus les compteurs de la précédente répétition. Deux nouvelles clés personnelles `demo-user`, valides 24 heures, ont été créées pour les deux souscriptions et conservées uniquement dans les fichiers privés locaux.

Deux séquences `make traffic quota-test usage` ont produit :

- quota normal : **10 appels HTTP 200, 275 tokens** ;
- petit quota : **4 appels HTTP 200, 191 tokens**, puis **2 refus HTTP 429** au total.

Les compteurs directs de Limitador et les requêtes Prometheus/Thanos ont confirmé ces valeurs. Le dashboard **MaaS démo** a été vérifié visuellement : **275 tokens**, **10 appels autorisés**, **2 appels refusés**, avec une courbe de consommation alimentée pour les deux souscriptions. Les titres précisent désormais le quota concerné et le mode de simulation CPU.

Une requête de repli affiche zéro avant le premier appel uniquement si la collecte Limitador est saine. Les deux cas ont été testés via l'API Prometheus : série absente avec collecte saine → zéro ; série absente sans collecte saine → résultat vide, donc **No data**. Les trois cartes restent des cumuls depuis le démarrage du service, indépendamment de la période choisie.

La configuration native **Usage** attend sur cette installation des noms de métriques avec suffixe `_total` et une dimension `user`, absents des compteurs utilisés par la démo. Le tableau natif n'a pas été modifié. La [fiche de lecture du dashboard](LIRE-LE-DASHBOARD.md) décrit cette limite, les ajouts du kit et la procédure pour produire de nouveaux appels avant une présentation.
