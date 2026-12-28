#!/usr/bin/env bash
# Reaplica el parche cross-platform (v1.6.1) al plugin local_rag instalado en Hermes.
# Solo para reinstalaciones de la MISMA version (1.6.1). Ver FORK.md antes de
# usarlo tras un update a una version nueva.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
PLUGIN="${LOCALAPPDATA:-$HOME/AppData/Local}/hermes/plugins/local_rag"

[ -d "$PLUGIN" ] || { echo "ERROR: no existe $PLUGIN"; exit 1; }

FILES="backfill.py cli.py embedder.py images.py plugin.yaml provider.py visual.py win_embedder.py"
for f in $FILES; do
  cp "$HERE/local_rag/$f" "$PLUGIN/$f"
  echo "  + $f"
done
mkdir -p "$PLUGIN/dashboard"
cp "$HERE/local_rag/dashboard/plugin_api.py" "$PLUGIN/dashboard/plugin_api.py"
echo "  + dashboard/plugin_api.py"

echo
echo "OK: parche reaplicado en $PLUGIN"
echo "CRITICO: reinicia el GATEWAY de Hermes (cierra y reabre la app / sesiones)"
echo "para que recargue los modulos del plugin; el gateway cachea en sys.modules."
