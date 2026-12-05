# Lab 4 — Réponses aux questions

## Étape 1 — Dépôt GitHub et branches GitFlow

1. **Quelle est la différence entre un dépôt local et un dépôt distant ?**  
   Le dépôt local est sur mon Mac. J’y fais mes commits. Le dépôt distant est sur GitHub, où je peux partager ces commits avec l’équipe.

2. **Pourquoi créer `develop` plutôt que développer directement sur `main` ?**  
   `develop` permet de regrouper et de tester les nouvelles fonctionnalités. `main` reste la branche des versions stables.

3. **Quel est le rôle de `git push -u origin develop` ?**  
   La commande publie `develop` sur GitHub et associe ma branche locale à `origin/develop`. Ensuite, depuis `develop`, je peux utiliser simplement `git push`.

## Étape 2 — Variables, secrets et environnement

1. **Pourquoi `F1_GATE_THRESHOLD` est-il une variable ordinaire ?**  
   C’est le seuil que le modèle doit atteindre pour être validé. L’équipe peut voir et modifier cette valeur sans exposer un accès.

2. **Pourquoi stocker une clé SSH ou un vrai token comme secret ?**  
   Une clé ou un token donne accès à un serveur ou à un service. GitHub Actions peut utiliser le secret pendant l’exécution sans enregistrer sa valeur dans le code.

3. **Quelle différence existe-t-il entre une branche et un environnement de déploiement ?**  
   La branche indique quelle version du code on utilise. L’environnement indique où on la livre, par exemple en `staging` pour les essais.

## Étapes 3 et 4 — Workflow CI/CD

1. **Pourquoi commiter le workflow sur `develop` ?**  
   `develop` contient déjà le pipeline DVC. On peut donc vérifier que le workflow fonctionne avec le projet complet avant de l’intégrer à `main`.

2. **Pourquoi le job `cd` ne s’exécute-t-il pas sur `feature/*` ?**  
   Le workflow réserve la livraison simulée aux pushs sur `main`, après la réussite de la validation ML.

3. **Quel est le rôle de `needs: ci` ?**  
   `ml_validation` attend que `ci` réussisse avant de démarrer. Sa propre condition de branche et d’événement doit aussi être satisfaite.

4. **Quelle différence existe-t-il entre le cache pip et les artefacts ML ?**  
   Le cache pip accélère l’installation en réutilisant les téléchargements. Les artefacts ML sont les résultats du pipeline, comme le modèle et le rapport de métriques.

5. **Que se passe-t-il si le F1-score est inférieur au seuil ?**  
   Le contrôle qualité échoue. Les artefacts ML ne sont pas publiés et le job `cd` ne démarre pas.

6. **Pourquoi faire plus de contrôles sur `release/*` que sur `feature/*` ?**  
   Une branche `feature` reçoit un contrôle rapide du code. Sur une branche `release`, on vérifie aussi que le pipeline DVC tourne et que le modèle atteint le seuil avant la livraison.

7. **Pourquoi réintégrer les corrections de la release dans `develop` ?**  
   Pour que les prochaines versions récupèrent les corrections faites pendant la préparation de la release.

8. **Comment ajouter une approbation manuelle avant une livraison en production ?**  
   Dans GitHub, je crée l’environnement `production` et je configure `Required reviewers` si l’option est disponible. Je mets ensuite `environment: production` dans le job de livraison pour qu’il attende une approbation.