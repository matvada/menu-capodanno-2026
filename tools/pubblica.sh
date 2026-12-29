#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
repo="matvada/menu-capodanno-2026"
gh auth status
if [[ ! -e .git ]]; then
  git init -b main
  git add .
  git commit -m "Menù illustrato di Capodanno"
fi
if git remote get-url origin >/dev/null 2>&1; then
  echo "Esiste già un remote origin. Verificarlo prima di pubblicare." >&2
  exit 1
fi
if gh repo view "$repo" >/dev/null 2>&1; then
  echo "La repository $repo esiste già. Nessun dato è stato sovrascritto." >&2
  exit 1
fi
gh repo create "$repo" --public --source . --remote origin --push
if ! gh api --method POST "repos/$repo/pages" -f build_type=workflow >/dev/null; then
  echo "Attivare Pages in Settings → Pages → GitHub Actions, poi avviare il workflow da Actions."
else
  gh workflow run pages.yml --repo "$repo" || echo "Avviare il workflow da Actions."
fi
echo "Repository https://github.com/$repo"
echo "Indirizzo previsto https://matvada.github.io/menu-capodanno-2026/ dopo il completamento del workflow."
