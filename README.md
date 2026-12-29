# Bibliothèque de skills

Chaque dossier sous `skills/` contient un skill autonome avec son guide, ses ressources et ses tests.

## Catalogue

| Skill | Usage |
| --- | --- |
| [run-watch](skills/run-watch/README.md) | Créer une veille quotidienne ou hebdomadaire. Le premier lancement prépare automatiquement uv et Python. |

## Installation avec Vercel Skills

Il faut Node.js et un accès GitHub au dépôt privé. Pour consulter le catalogue puis installer le skill de ton choix dans ton profil utilisateur, utilise les commandes suivantes.

```sh
npx skills add yanix2445/skills --list
npx skills add yanix2445/skills --skill run-watch -g
```

Remplace `run-watch` par le nom souhaité. Choisis les agents dans le menu, puis ouvre une nouvelle session. Vérifie les fichiers existants avant de confirmer un remplacement.

## Développement

Crée `skills/nom-du-skill/SKILL.md` et garde la documentation, les scripts, les ressources et les tests associés dans ce dossier. Utilise des chemins relatifs. Conserve les secrets et les données personnelles hors de Git.

Teste la détection depuis la racine avec `npx skills add . --list`. Suis les instructions de test du skill concerné. Nomme les versions par skill, par exemple `run-watch-v2.0.1`, et conserve les tags existants.
