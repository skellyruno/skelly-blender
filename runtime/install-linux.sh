#!/usr/bin/env bash
set -euo pipefail
version=4.5.17
archive="blender-$version-linux-x64.tar.xz"
cache="${SKELL_BLENDER_CACHE:-$HOME/.cache/skell/blender}"
mkdir -p "$cache"
cache="$(cd "$cache" && pwd)"
cd "$cache"
fetch() {
  local name="$1"
  local base
  for base in https://download.blender.org/release/Blender4.5 https://mirror.blender.org/release/Blender4.5; do
    if curl --fail --location --silent --show-error --connect-timeout 20 --max-time 600 --retry 2 "$base/$name" -o "$name.part"; then
      mv "$name.part" "$name"
      return 0
    fi
  done
  rm -f "$name.part"
  return 1
}
if [[ ! -s "blender-$version.sha256" ]]; then fetch "blender-$version.sha256"; fi
python3 - "$archive" "blender-$version.sha256" <<'PY'
import pathlib,re,sys
archive, manifest = sys.argv[1:]
rows = []
for line in pathlib.Path(manifest).read_text().splitlines():
    parts = line.split()
    if len(parts)==2 and parts[1].lstrip('*') == archive and re.fullmatch('[a-fA-F0-9]{64}',parts[0]):
        rows.append(parts[0].lower())
if len(rows)!=1: raise SystemExit('Official checksum entry missing or ambiguous')
pathlib.Path(archive+'.sha256').write_text(rows[0]+'  '+archive+'\n')
PY
if [[ ! -s "$archive" ]] || ! sha256sum --check "$archive.sha256" >&2; then
  fetch "$archive"
fi
sha256sum --check "$archive.sha256" >&2
folder="blender-$version-linux-x64"
if [[ ! -x "$folder/blender" ]]; then
  staging="$(mktemp -d "$cache/extract.XXXXXX")"
  trap 'rm -rf "$staging"' EXIT
  tar -xJf "$archive" -C "$staging"
  test -x "$staging/$folder/blender"
  if [[ -e "$folder" ]]; then echo 'Existing incomplete installation; remove it manually.' >&2; exit 1; fi
  mv "$staging/$folder" "$folder"
fi
"$cache/$folder/blender" --version >&2
printf '%s\n' "$cache/$folder/blender"
