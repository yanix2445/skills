# Créer, tester et publier un skill

Ce guide explique comment ajouter un skill en Markdown dans ce dépôt, vérifier sa détection par Vercel Skills, le taguer sur GitHub et l'installer dans `~/.agents/skills/`.

## Prérequis

- `git` avec un accès en écriture au dépôt (ou à ton fork)
- Node.js (`npx`) pour lancer Vercel Skills

Sur une machine vierge, clone le dépôt :

```sh
git clone https://github.com/yanix2445/skills.git
cd skills
```

## Créer le dossier du skill

Crée un dossier en minuscules avec tirets sous `skills/` et ajoute un fichier `SKILL.md` :

```text
skills/<nom-du-skill>/
├── SKILL.md            # Obligatoire : frontmatter YAML et instructions agent
├── references/         # Optionnel : doc détaillée lue seulement si besoin
├── scripts/            # Optionnel : scripts dédiés au skill
└── .gitignore          # Optionnel : exclusions propres à ce skill
```

Ajoute le frontmatter minimal en tête de `SKILL.md` :

```markdown
---
name: nom-du-skill
description: Ce que fait le skill et dans quel cas l'agent doit l'activer.
argument-hint: "[options]"
---

Instructions concrètes pour l'agent.
```

Utilise uniquement des chemins relatifs (`references/usage.md`, `scripts/check.sh`) pour que le skill fonctionne après installation dans `~/.agents/skills/`. Garde `SKILL.md` court et déplace les références longues dans `references/`.

Comme le dépôt est public, ne commite aucune clé API, aucun token ni aucune donnée personnelle. Les fichiers `.env*`, `.tmp/`, `.DS_Store` et `node_modules/` sont déjà ignorés dans [`.gitignore`](../.gitignore).

## Vérifier la détection en local

Depuis la racine du dépôt, lance :

```sh
npx skills add . --list
```

Vérifie que le nouveau skill apparaît sous `Available Skills` avec son nom et sa description. Lance ensuite les tests ou commandes propres au skill avant de commiter.

## Versionner et publier le skill

Mets à jour la section **Skills disponibles** dans [`README.md`](../README.md), puis publie une version dédiée au format `<nom-du-skill>-vMAJOR.MINOR.PATCH` (par exemple `check-agent-quotas-v1.0.0`) :

```sh
git add skills/<nom-du-skill> README.md
git commit -m "feat(<nom-du-skill>): ajouter le skill <nom-du-skill>"

# Créer un tag annoté dédié à ce skill
git tag -a <nom-du-skill>-v1.0.0 -m "Release <nom-du-skill> v1.0.0"

# Pousser la branche et le tag annoté
git push origin main --follow-tags
```

Laisse les anciens tags dans l'historique Git, même lorsqu'un skill est retiré.

## Installer et vérifier le snapshot

Installe le skill depuis GitHub dans ton profil utilisateur :

```sh
npx skills add yanix2445/skills --skill <nom-du-skill> -g
```

Choisis tes agents dans le menu interactif, puis ouvre une nouvelle session pour tester le déclenchement du skill.

Les agents lisent uniquement la copie installée dans `~/.agents/skills/<nom-du-skill>/`. Pour modifier le skill plus tard, édite les sources dans ce dépôt, pousse une nouvelle version, puis réinstalle après avoir comparé les diffs.
