# MLOps Lab 01

Ce projet entraîne un modèle de prédiction du churn à partir de données synthétiques.

## Lancer le pipeline sur macOS

Depuis la racine du projet, active l'environnement virtuel, génère les données, prépare-les, puis lance l'entraînement.

```bash
source venv_mlops/bin/activate
python src/generate_data.py
python src/prepare_data.py
python src/train.py
```

Le workflow CI vérifie la syntaxe Python du projet.
