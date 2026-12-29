# Bibliothèque de skills

Un dossier autonome par skill dans `skills/`. Les versions Git portent le nom du skill, par exemple `run-watch-v2.0.1`.

## Installation de run-watch

**En installant run-watch sur macOS, Linux ou Windows, vous acceptez la préparation automatique de uv 0.14.0 et de Python 3.15.3 géré par uv, sans confirmation supplémentaire.** Le lanceur réutilise les prérequis présents. Si vous copiez le dossier sans utiliser le script d’installation, cette préparation a lieu à la première utilisation.

L’installateur copie le skill dans `~/.agents/skills/run-watch/` et relie Claude Code à ce dossier. Le clone peut ensuite être déplacé sans affecter l’installation. Une réinstallation identique est sans effet sur le skill. Si une ancienne installation, une personnalisation ou un lien vers le clone existe, le script s’arrête. Pour changer de version, sauvegardez le dossier installé et tout ancien lien direct de Claude Code hors des dossiers de skills, puis relancez le script depuis la version choisie.

Les composants manquants nécessitent Internet et un dossier personnel accessible en écriture. Les lanceurs vérifient les versions exactes. Le lanceur gère lui-même les installations nécessaires. [Détails et dépannage](skills/run-watch/references/runtime.md).

**macOS** — Si uv manque, priorité à Homebrew déjà installé quand la version stable prévue est disponible en binaire. Sinon le lanceur utilise Astral, sans installer Homebrew.

**Linux** — Un seul installateur Astral pour toutes les distributions compatibles. La disponibilité dépend du processeur et des bibliothèques système. Il faut sh, curl, mktemp et sha256sum ou shasum pour le démarrage sans uv.

Les deux systèmes utilisent la même commande depuis le dépôt cloné.

```sh
sh link-skills.sh run-watch
sh "$HOME/.agents/skills/run-watch/scripts/python.sh" "$HOME/.agents/skills/run-watch/scripts/run.py" doctor
```

**Windows natif** — Depuis PowerShell, avec scripts autorisés, jonctions NTFS et curl.exe pour les flux.

```powershell
.\link-skills.ps1
.\skills\run-watch\scripts\python.ps1 .\skills\run-watch\scripts\run.py doctor
```

**Treg facultatif** — Pour utiliser la CLI, placer le [binaire officiel 1.4.0](https://github.com/superdesigndev/treg/releases/tag/v1.4.0) correspondant au système et au processeur dans le PATH. Utiliser `treg login` puis `treg whoami`. La connexion reste manuelle.

Ouvrir une nouvelle session. Utiliser `$run-watch test` dans Codex ou `/run-watch test` dans Claude Code. Les scripts déterministes utilisent Python 3.15.3, les données de fuseaux horaires et curl pour les flux. La recherche, la vérification et la rédaction nécessitent un agent. Treg reste facultatif. La veille utilise en priorité sa CLI native 1.4.0, puis le connecteur MCP si la CLI est indisponible ou déconnectée. Si les deux accès échouent, elle continue sur les sources publiques. Seul le message final de la tâche planifiée propose alors de connecter Treg. Un refus désactive les deux accès et ce rappel. Demander « sans Treg » pour une édition ou ajouter `"treg": false` dans les réglages privés pour le désactiver durablement. La variable `RUN_WATCH_NO_TREG=1` le désactive aussi pour une exécution. La veille utilise alors les flux RSS et Atom, les pages publiques et les sous-titres disponibles. Pour connecter la CLI, exécuter `sh skills/run-watch/scripts/treg.sh login` puis vérifier avec `sh skills/run-watch/scripts/treg.sh whoami`. Sans connexion, la veille continue sur les sources publiques. Par défaut, les éditions restent locales.

## Première utilisation

Le skill présente les versions, les outils réutilisés, les nouvelles installations et leurs commandes. Le bilan local reste dans `~/.local/share/run-watch/runtime/installation.json`. Les téléchargements utilisent les contrôles SHA-256 des lanceurs et gestionnaires. Pour changer de méthode, demander au skill de passer à Astral ou à un uv déjà présent dans le PATH. La préférence est mémorisée après validation. Les outils préexistants ou partagés restent en place.

Lancer `$run-watch setup` dans Codex ou `/run-watch setup` dans Claude Code. L’agent propose le catalogue technologique fourni, des retouches ciblées ou un catalogue indépendant (Markdown, JSON, CSV, OPML ou création accompagnée). Il fait valider les rubriques et les préférences avant l’enregistrement.

- `$run-watch setup art` crée une veille distincte.
- `$run-watch sources art` et `$run-watch topics art` modifient ses sources et ses rubriques.
- `$run-watch settings art` règle le dossier, les noms et la présentation.
- `$run-watch doctor art` vérifie la configuration et les connexions activées avec l’agent. La commande Python doctor seule reste hors ligne.
- `$run-watch test art` analyse les dernières 24 heures dans un dossier temporaire, sans envoi ni appel payant.
- `$run-watch demo art` produit un aperçu fictif hors ligne.
- `$run-watch daily art` et `$run-watch weekly art` archivent une édition. La distribution dépend des autorisations du profil.

Pour une tâche planifiée, indiquer le profil dans chaque consigne. Le skill ne crée aucune programmation. Voir le [guide des profils](skills/run-watch/references/profiles.md) pour les formats et réglages.

## Configuration privée

Les valeurs de `skills/run-watch/config/settings.json` peuvent être surchargées dans `~/.config/run-watch/settings.json` ou via le chemin RUN_WATCH_CONFIG. Les champs sender et recipient sont facultatifs. Conserver les identifiants hors du dépôt. Les nouvelles installations utilisent `~/Documents/Veilles/` par défaut. Un profil nommé `tech` écrit dans `~/Documents/Veilles/tech/`. Les chemins personnalisés et les anciennes bases restent prioritaires. Ne pas activer les appels payants sur plusieurs machines, le budget local ne se synchronise pas.

Voir le [guide](skills/run-watch/references/run.md). Les vignettes de démonstration proviennent des publications liées dans examples/demo.json et restent réservées à cet aperçu privé.

## Cloner la bibliothèque

```sh
git clone git@github.com:yanix2445/skills.git
cd skills
sh check.sh
```

Le contrôle utilise un dossier utilisateur temporaire. Il vérifie la copie indépendante, le lien Claude Code, la préservation des personnalisations, le diagnostic de run-watch, le budget simulé et le rendu de la newsletter. Il génère une démo hors ligne sans envoyer de courriel. GitHub Actions répète ces contrôles sur les demandes de fusion et les changements de `main`.

## Réception par e-mail

Au premier démarrage, choisis les archives seules ou les archives avec e-mail. Pour un profil existant, utilise `$run-watch settings`. Choisis le compte et le destinataire, puis autorise chaque envoi ou les deux éditions récurrentes. Le mail de démonstration nécessite un accord distinct.

L’agent vérifie le compte et la prise en charge du HTML avant chaque envoi. Gmail, Outlook, SMTP et Resend nécessitent une intégration compatible dans l’environnement de la tâche. Si la connexion expire, les archives restent disponibles et la tâche indique comment se reconnecter. [Guide de distribution](skills/run-watch/references/delivery.md).

## Ajouter un skill

Créer `skills/nom-du-skill/SKILL.md` et y joindre les ressources nécessaires dans le même dossier. Utiliser des chemins relatifs et conserver les secrets hors de Git. Tester avec `sh check.sh`, puis créer un tag propre au skill lors de la publication d’une version. Conserver les tags existants.


## Archives locales

Chaque profil conserve deux fichiers par édition, par exemple `daily/2026-12-27.md` et `daily/2026-12-27.html`. Les éditions hebdomadaires utilisent la semaine ISO, par exemple `weekly/2026-W52.html`. Le HTML embarque les images.

La base privée `.data/watch.sqlite3` conserve les collectes, les articles, le JSON éditorial, les liens entre articles et éditions, ainsi que les confirmations de livraison. Sauvegarder le dossier complet. Le budget Treg reste commun aux profils.

Le dimanche, la synthèse réutilise les sept dernières journées en base. Les journées absentes sont signalées. La coupure par défaut est 18 h dans le fuseau du profil. Aucune tâche ni livraison automatique n’est activée par ces commandes. Voir le [guide des commandes](skills/run-watch/references/run.md).
