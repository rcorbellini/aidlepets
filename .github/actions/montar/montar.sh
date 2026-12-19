#!/usr/bin/env bash
# Monta `_montagem/` (veja action.yml). Lê ANTES ("true" ou "false") e, se o Cardline ficar privado, CARDLINE_TOKEN.
set -euo pipefail
WS="$GITHUB_WORKSPACE"
OUT="$WS/_montagem"
TMP="${RUNNER_TEMP:-/tmp}/montar"
SINC="$WS/.github/sincronia"
URL="https://github.com/rcorbellini/Cardline.git"
GIT_AUTH=()
if [ -n "${CARDLINE_TOKEN:-}" ]; then
  GIT_AUTH=(-c "http.https://github.com/.extraheader=AUTHORIZATION: basic $(printf 'x-access-token:%s' "$CARDLINE_TOKEN" | base64 -w0)")
fi

ref_of() { git -C "$WS" show "$1:.github/sincronia/cardline.ref" 2>/dev/null | tr -d '[:space:]' || true; }

HEAD_REF="$(ref_of HEAD)"
if [ -z "$HEAD_REF" ]; then
  echo "::error::Falta o .github/sincronia/cardline.ref: rode a sincronia com o Cardline (Actions → Sincronizar com o Cardline)."
  exit 1
fi
SIDES=(head)
BASE_REF=""
if [ "${ANTES:-true}" = "true" ] && git -C "$WS" rev-parse -q --verify 'HEAD^1' >/dev/null; then
  BASE_REF="$(ref_of 'HEAD^1')"
  BASE_REF="${BASE_REF:-$HEAD_REF}"  # a main de antes sem cardline.ref (a primeira importação): o mesmo núcleo, sem os pets
  SIDES=(base head)
fi

rm -rf "$TMP" "$OUT"
mkdir -p "$TMP" "$OUT"
git init -q "$TMP/nucleo"
REFS=("$HEAD_REF")
if [ -n "$BASE_REF" ] && [ "$BASE_REF" != "$HEAD_REF" ]; then REFS+=("$BASE_REF"); fi
echo "Baixando o núcleo do Cardline: ${REFS[*]}"
git "${GIT_AUTH[@]}" -C "$TMP/nucleo" fetch -q --depth 1 "$URL" "${REFS[@]}"

git init -q "$OUT"
for side in "${SIDES[@]}"; do
  if [ "$side" = base ]; then ref="$BASE_REF"; commit='HEAD^1'; else ref="$HEAD_REF"; commit=HEAD; fi
  mkdir -p "$TMP/$side/nucleo" "$TMP/$side/pets"
  git -C "$TMP/nucleo" archive "$ref" | tar -x -C "$TMP/$side/nucleo"
  git -C "$WS" archive "$commit" | tar -x -C "$TMP/$side/pets"
  python3 -I "$SINC/montar.py" --nucleo "$TMP/$side/nucleo" --pets "$TMP/$side/pets" --saida "$OUT" \
    --regras "$SINC/caminhos.txt"
  git -C "$OUT" add -A
  git -C "$OUT" -c user.name=esteira -c user.email=esteira@aidlepets.invalid commit -q --allow-empty \
    -m "$side: aidlepets $(git -C "$WS" rev-parse --short "$commit"), Cardline ${ref:0:7}"
  rm -rf "$TMP/$side"
done
git -C "$OUT" log --oneline
{
  echo "### A montagem"
  echo ""
  echo "O núcleo do Cardline em \`${HEAD_REF:0:7}\` com os pets de \`$(git -C "$WS" rev-parse --short HEAD)\`."
  if [ -n "$BASE_REF" ]; then
    echo "A main de antes: o núcleo em \`${BASE_REF:0:7}\` com os pets de \`$(git -C "$WS" rev-parse --short 'HEAD^1')\`."
  fi
} >> "${GITHUB_STEP_SUMMARY:-/dev/null}"
