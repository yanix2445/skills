<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/banner-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset=".github/banner-light.svg" />
  <img alt="yanix2445/skills — Bibliothèque de skills en Markdown pour Claude Code, Codex et Antigravity distribués via Vercel Skills" src=".github/banner-dark.svg" width="100%" />
</picture>

# Skills

Ma bibliothèque de skills  (`SKILL.md`) pour Claude Code, Codex et Antigravity. Tout est regroupé dans un seul dépôt versionné et s'installe avec Vercel Skills, sans recopier de fichiers entre `.claude/`, `.codex/` et `.gemini/` ni éditer `~/.agents/skills/` à la main.

## Pourquoi ce dépôt

En utilisant ces trois agents en parallèle, garder les mêmes instructions dans chaque dossier finit vite par dériver. Les catalogues communautaires comme `skills.sh` dépannent pour les besoins génériques, mais ils ne connaissent pas mes scripts locaux.

Ici, chaque skill a son dossier sous `skills/`, porte ses propres tags (`<nom>-vX.Y.Z`) et se déploie sur les trois agents avec une commande. C'est mon dépôt perso, écrit et testé sur macOS (Apple Silicon), pas un catalogue multi-OS prêt à l'emploi : si tu reprends la structure ou un skill, vérifie ses prérequis avant.

## Installation avec Vercel Skills

Il te faut <kbd>Node.js</kbd> (`npx`).

```sh
# Lister les skills du dépôt
npx skills add yanix2445/skills --list

# Installer un skill en global (~/.agents/skills/)
npx skills add yanix2445/skills --skill <nom-du-skill> -g
```

<details>
<summary>Voir la sortie de <code>npx skills add yanix2445/skills --list</code></summary>

```text
┌   skills
│
◇  Source: https://github.com/yanix2445/skills.git
◇  Found 2 skills
│
◇  Available Skills
│    check-agent-quotas
│      Checks presence, sign-in state, CLI binary paths, remaining 5h/7d quotas,
│      provenance/scope and active-session token usage for Codex, Antigravity
│      and Claude Code via agent-quotas.
│
│    rss-feeds
│      Fetches, filters, deduplicates and extracts Markdown from RSS, Atom and
│      JSON Feed sources with user profile, presets and closed tags via
│      rss-feeds. Use when checking tech watch, configuring a watch profile,
│      running -p presets or --new digests, or extracting articles.
│
└  Use --skill <name> to install specific skills
```

</details>

Choisis tes agents dans le menu interactif, puis ouvre une nouvelle session pour charger le skill. Si une version existe déjà sur ta machine, compare les diffs avant d'écraser une modif locale.

## Skills disponibles

Deux skills publiés pour le moment. J'ajoute les suivants quand ils ont tourné assez longtemps sur mon poste pour être fiables.

| Skill | Version | Ce qu'il fait | Prérequis | Documentation |
| :--- | :---: | :--- | :--- | :--- |
| [`check-agent-quotas`](#check-agent-quotas) | `v1.2.0` | Vérifie présence, connexion, binaires, quotas, provenance/portée et tokens consommés par session 5 h / 7 jours de Codex, Antigravity et Claude Code via `agent-quotas` (zéro token LLM). | `agent-quotas` (macOS / Homebrew / `uv`) | [`SKILL.md`](skills/check-agent-quotas/SKILL.md) · [`usage.md`](skills/check-agent-quotas/references/usage.md) |
| [`rss-feeds`](#rss-feeds) | `v1.2.0` | Veille RSS, Atom et JSON Feed (sites, GitHub, YouTube, Reddit) avec profil embarqué (`profile`), presets (`-p`), catalogue fermé de tags (`tags`), tri prioritaire (★), marque-pages (`--consumer`), archive longue durée et extraction Markdown parallèle via `rss-feeds`. | `rss-feeds` (macOS / Homebrew / `uv`) | [`SKILL.md`](skills/rss-feeds/SKILL.md) · [`usage.md`](skills/rss-feeds/references/usage.md) |

### `check-agent-quotas`

> [!NOTE]
> Ce skill pilote mon CLI local `agent-quotas` (testé sur macOS avec Homebrew et `uv`), qui n'est pas hébergé dans ce dépôt. Toute la mise en place est détaillée dans [`references/usage.md`](skills/check-agent-quotas/references/usage.md).

```sh
npx skills add yanix2445/skills --skill check-agent-quotas -g
```

Exemple de sortie lue par l'agent (`agent-quotas --llm`) :

```text
codex  | connected    | 5h=64%(4h23m,9.7Mtok) 7d=80%(6j18h,36.9Mtok)
agy    | connected    | gemini:5h=64%(2h20m,9.3Mtok),7d=62%(3j19h,49.5Mtok) claude:5h=100%(0tok),7d=100%(0tok)
claude | disconnected
```

<details>
<summary>Autres modes couverts par le skill (<code>--json</code>, <code>--pretty</code>, Python)</summary>

- `agent-quotas --json` : sortie JSON structurée (activée automatiquement dans un pipe)
- `agent-quotas --pretty` : carte visuelle dans le terminal
- `from agent_quotas import get_quotas` : import Python direct

</details>

### `rss-feeds`

> [!NOTE]
> Ce skill pilote mon CLI local `rss-feeds` (script autonome `uv` sur macOS), dont l'installation et les schémas de sortie sont détaillés dans [`references/usage.md`](skills/rss-feeds/references/usage.md).

```sh
npx skills add yanix2445/skills --skill rss-feeds -g
```

Exemple de veille lue par l'agent (`rss-feeds -t secu --from 10mn --to 12h --max 2 --llm`) :

```text
articles=2 feeds_ok=2/2
- [IT-Connect] 2026-12-30 20:57 | La fondation Apache piratée à cause d'une démo en ligne | https://www.it-connect.fr/fondation-apache-piratage-demo-syncope-cve-2026-149407/
  Un pirate est entré dans l'infrastructure de la fondation Apache via une démo publique de Syncope avec un accès administrateur...
- [CERT-FR] 2026-12-30 00:00 | Multiples vulnérabilités dans Meteor | https://www.cert.cyber.gouv.fr/avis/CERTFR-2026-AVI-1758/
  De multiples vulnérabilités ont été découvertes dans Meteor...
```

<details>
<summary>Autres modes couverts par le skill (<code>profile</code>, <code>tags</code>, <code>-p</code>, <code>extract</code>, <code>--json</code>, Python)</summary>

- `rss-feeds profile setup` / `profile set` : profil de veille embarqué (`about` <= 700 car., mots prioritaires ★ en mot entier/`*`, exclusions globales, budget tokens et durée d'archive)
- `rss-feeds -p matin --llm` / `rss-feeds tags` : presets nommés (marque-page partagé matin/soir, alerte ★) et catalogue fermé de tags décrits
- `rss-feeds extract <url1> <url2> --llm` : extraction Markdown parallèle d'un ou plusieurs articles complets
- `rss-feeds add https://github.com/astral-sh/uv` / `https://www.youtube.com/@fireship` : conversion automatique GitHub Releases, chaînes YouTube et Reddit + exclusions anti-pubs (`-x`)
- `rss-feeds check` & `rss-feeds state prune` : diagnostic de santé des flux et gestion protégée de l'archive SQLite
- `from rss_feeds import fetch_feeds, extract_article, extract_articles` : import Python direct

</details>

## Organisation du dépôt

```text
.
├── .github/                  # Bannières SVG (dark et light)
├── docs/
│   └── creer-un-skill.md     # Guide pour créer, tester et publier un skill
├── skills/
│   ├── check-agent-quotas/
│   │   ├── SKILL.md          # Instructions chargées par l'agent
│   │   └── references/
│   │       └── usage.md      # Référence complète lue à la demande
│   └── rss-feeds/
│       ├── SKILL.md          # Instructions chargées par l'agent
│       └── references/
│           └── usage.md      # Référence complète lue à la demande
├── LICENSE                   # Licence MIT
├── README.md
└── .gitignore
```

Chaque dossier sous `skills/` est autonome et n'utilise que des chemins relatifs. Les agents ne lisent pas ce dépôt mais la copie installée dans `~/.agents/skills/` via `npx skills add -g` : je peux modifier un skill ici sans casser une session en cours tant que je ne réinstalle pas.

## Statut, documentation et licence

Dépôt démarré en décembre 2026 et mis à jour au fil de mes besoins sur macOS, avec un tag indépendant par skill (`<nom>-vX.Y.Z`). Pour ajouter, tester ou publier un skill depuis cette structure, suis le guide [`docs/creer-un-skill.md`](docs/creer-un-skill.md). Publié sous licence [MIT](LICENSE).
