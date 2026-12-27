# Bibliothèque de skills

Un dossier autonome par skill dans `skills/`. Les versions Git portent le nom du skill, par exemple `run-watch-v1.0.0`.

## Installation de run-watch

Depuis le dossier cloné sur macOS ou Linux, si les destinations sont libres, relier la même source aux deux applications.

```sh
sh link-skills.sh run-watch
python3 -B skills/run-watch/scripts/run.py doctor
python3 -B skills/run-watch/scripts/run.py demo
```

Ouvrir une nouvelle session. Utiliser `$run-watch test` dans Codex ou `/run-watch test` dans Claude Code. Les scripts déterministes utilisent Python 3.11+, les données de fuseaux horaires et curl pour les flux. La recherche, la vérification et la rédaction nécessitent un agent. Treg reste facultatif. Aucun envoi automatique.

## Configuration privée

Les valeurs de `skills/run-watch/config/settings.json` peuvent être surchargées dans `~/.config/run-watch/settings.json` ou via le chemin RUN_WATCH_CONFIG. Les champs sender et recipient sont facultatifs. Conserver les identifiants hors du dépôt. Le dossier de sortie par défaut est `~/.local/share/run-watch`. Ne pas activer les appels payants sur plusieurs machines, le budget local ne se synchronise pas.

Voir le [guide](skills/run-watch/references/run.md). Les vignettes de démonstration proviennent des publications liées dans examples/demo.json et restent réservées à cet aperçu privé.
