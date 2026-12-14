#!/usr/bin/env bash
# Exporta el juego para la web (build "release": sin el modo de prueba) y arma el zip para itch.io.
#
#   bash herramientas/exportar_web.sh
#
# Deja build/web/ (para probar local) y build/rena_web.zip (lo que se sube a itch.io).
# Para probarlo en la compu: python3 -m http.server 8060 --directory build/web  y abrir http://localhost:8060
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf build/web build/rena_web.zip
mkdir -p build/web
godot --headless --editor --quit --path . > /dev/null 2>&1 || true      # importa lo nuevo
godot --headless --path . --export-release "Web" build/web/index.html
# Las fotos personales nunca tienen que entrar: si aparece alguna en el paquete, se corta acá.
if strings build/web/index.pck | grep -q "referencias/"; then
	echo "ERROR: el paquete tiene archivos de arte/referencias (fotos personales). No se sube." >&2
	exit 1
fi
(cd build/web && zip -q -r ../rena_web.zip .)
du -sh build/web build/rena_web.zip
