#!/bin/bash
# Pruebas del juego, en paralelo (cuatro procesos como mucho). Uso: bash tools/pruebas.sh
# Con ComfyUI generando (falta memoria): ESPERA=300 A_LA_VEZ=2 bash tools/pruebas.sh
cd "$(dirname "$0")/.."
G=${GODOT:-/d/dev/godot47/Godot_v4.7-stable_win64_console.exe}
L=${TMPDIR:-/tmp}/pruebas; mkdir -p "$L"; rm -f "$L"/*.log "$L"/*.sal
run() { timeout ${ESPERA:-75} "$G" --headless --path . "res://tools/$1.tscn" ${2:+-- $2 $3} > "$L/$1$2.log" 2>&1; echo $? > "$L/$1$2.sal"; }
export -f run; export G L
printf '%s\n' "TestPartida 0 2" "TestPartida 3 5" "TestPartida 6 8" "TestPartida 9 11" "TestPartida 12 14" "TestPartida 15 17" "TestPartida 18 20" TestCap1 TestBoard CheckEdits CheckNotes | xargs -P ${A_LA_VEZ:-4} -I{} bash -c 'run {}'
grep -ah 'FAIL\]\|^cap \|PARTIDA\|Comprobaciones\|comprobaciones\|SCRIPT ERROR\|Parse Error\|errs=' "$L"/*.log | sort | uniq -c | cut -c1-330
for f in "$L"/*.sal; do echo "$(basename "$f" .sal): salida $(cat "$f")"; done
