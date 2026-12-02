# Portable Blender runtime

Pinned official Blender 4.5.17 LTS Linux x64. Download is checksum-verified before extraction. Reuse the original archive and checksum instead of downloading again. No system DNS, Python, or core libraries replaced. Local usage: `BLENDER_BIN="$(bash runtime/install-linux.sh)"` then `"$BLENDER_BIN" --background --factory-startup --python-exit-code 1 --python tests/runtime_smoke.py -- "$PWD/evidence"`.

GitHub Actions creates a native render, editable BLEND, GLB, log and result JSON. The offline archive is a short-lived artifact, not a committed binary. Runtime and toolkit quality remain unverified until execution evidence is reviewed. Local installation in ChatGPT was blocked by network resolution. This milestone does not replace the previous toolkit distribution.
