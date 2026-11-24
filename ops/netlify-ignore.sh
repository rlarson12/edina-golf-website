#!/bin/bash
# Netlify runs this before every build (netlify.toml: ignore).
#   exit 0 = skip the build
#   exit 1 = build
# The build is skipped only when we can PROVE that every changed file is docs,
# ops scripts, git hooks, or markdown. Any doubt means build.

[ -n "${CACHED_COMMIT_REF:-}" ] || exit 1
[ -n "${COMMIT_REF:-}" ] || exit 1
git cat-file -e "${CACHED_COMMIT_REF}^{commit}" 2>/dev/null || exit 1
git cat-file -e "${COMMIT_REF}^{commit}" 2>/dev/null || exit 1

changed="$(git diff --name-only "$CACHED_COMMIT_REF" "$COMMIT_REF")" || exit 1
[ -n "$changed" ] || exit 1

site_files="$(printf '%s\n' "$changed" | grep -vE '^(docs/|ops/|\.githooks/)|\.md$')"
if [ -z "$site_files" ]; then
  echo "Only docs/ops/markdown changed. Skipping build."
  exit 0
fi
echo "Site files changed. Building."
exit 1
