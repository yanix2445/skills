#!/bin/sh
# Link selected skills without overwriting existing installations.
set -eu
base=$(CDPATH= cd -- "$(dirname "$0")" && pwd -P)
if [ "$#" -eq 0 ]; then
  echo 'Usage: sh link-skills.sh run-watch [another-skill ...]' >&2
  exit 2
fi
for name do
  case "$name" in ''|*[!a-z0-9-]*) echo "Invalid skill name" >&2; exit 2;; esac
  source="$base/skills/$name"
  test -f "$source/SKILL.md" || { echo "Unknown skill: $name" >&2; exit 2; }
  for root in "$HOME/.agents/skills" "$HOME/.claude/skills"; do
    dest="$root/$name"
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      [ "$dest" -ef "$source" ] || { echo "Existing installation preserved: $dest" >&2; exit 1; }
    fi
  done
  if [ "$name" = run-watch ]; then
    sh "$source/scripts/python.sh"
  fi
  for root in "$HOME/.agents/skills" "$HOME/.claude/skills"; do
    mkdir -p "$root"
    dest="$root/$name"
    if [ ! -e "$dest" ] && [ ! -L "$dest" ]; then ln -s "$source" "$dest"; fi
    test -r "$dest/SKILL.md"
    echo "$dest -> $source"
  done
done
