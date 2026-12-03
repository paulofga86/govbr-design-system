#!/usr/bin/env bash
# Publica este site no catálogo de design systems da Youx, no GitLab.
#
# O catálogo não pode apontar para o GitHub pessoal: o script troca o endereço
# em todos os arquivos antes de enviar. Por isso não existe remoto "youx" aqui;
# enviar direto levaria os links errados.
set -euo pipefail
cd "$(dirname "$0")/.."

GITHUB="https://paulofga86.github.io/govbr-design-system"
YOUX="https://govbr-design-system-702c3e.gitlab.io"
REPO="git@gitlab.com:youx-group/ux-ui/design-system/govbr-design-system.git"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

git clone --quiet --depth 1 "$REPO" "$tmp"
find "$tmp" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
git archive HEAD | tar -x -C "$tmp"

grep -rl "$GITHUB" "$tmp" --exclude-dir=.git | while IFS= read -r arquivo; do
  perl -pi -e "s|\Q$GITHUB\E|$YOUX|g" "$arquivo"
done

if grep -rq "paulofga86" "$tmp" --exclude-dir=.git; then
  echo "Parei: ainda sobrou endereço do GitHub pessoal na cópia da Youx." >&2
  grep -rl "paulofga86" "$tmp" --exclude-dir=.git >&2
  exit 1
fi

cd "$tmp"
git add -A
if git diff --cached --quiet; then
  echo "Nada mudou no catálogo da Youx."
else
  git commit -q -m "Atualiza o site do design system ($(date +%Y-%m-%d))"
  git push -q origin main
  echo "Publicado. O site sai em $YOUX/ assim que o job pages terminar."
fi
