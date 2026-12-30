# Bibliothèque de skills

Chaque dossier sous `skills/` contient un skill autonome avec son guide, ses ressources et ses tests.

## Catalogue

- [`check-agent-quotas`](skills/check-agent-quotas/SKILL.md) — Vérifie la présence, la connexion, le chemin binaire et les quotas 5h/7j restants de Codex, Antigravity et Claude Code via `agent-quotas` (terminal, `--llm`, `--json` et import Python).

## Installation avec Vercel Skills

Il faut Node.js et un accès GitHub au dépôt privé. Pour consulter le catalogue puis installer le skill de ton choix dans ton profil utilisateur, utilise les commandes suivantes.

```sh
npx skills add yanix2445/skills --list
npx skills add yanix2445/skills --skill nom-du-skill -g
```

Remplace `nom-du-skill` par le nom souhaité. Choisis les agents dans le menu, puis ouvre une nouvelle session. Vérifie les fichiers existants avant de confirmer un remplacement.

## Développement

Crée `skills/nom-du-skill/SKILL.md` et garde la documentation, les scripts, les ressources et les tests associés dans ce dossier. Utilise des chemins relatifs. Conserve les secrets et les données personnelles hors de Git.

Teste la détection depuis la racine avec `npx skills add . --list`. Suis les instructions de test du skill concerné. Nomme les versions par skill, par exemple `nom-du-skill-v1.0.0`, et conserve les tags existants.
