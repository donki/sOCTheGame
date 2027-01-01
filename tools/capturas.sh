#!/bin/bash
# Abre una escena de capturas fuera de la pantalla y sin quitar el foco. Uso: bash tools/capturas.sh ShotMecanicas
cd "$(dirname "$0")/.."
[ -e override.cfg ] && { echo "ya hay un override.cfg: no se toca"; exit 1; }
trap 'rm -f override.cfg' EXIT
printf '[display]\nwindow/size/no_focus=true\nwindow/size/initial_position_type=0\nwindow/size/initial_position=Vector2i(-5000,-5000)\n' > override.cfg
timeout 60 "${GODOT:-/d/dev/godot47/Godot_v4.7-stable_win64_console.exe}" --path . "res://tools/$1.tscn" 2>&1 | grep -a 'SCRIPT\|ERROR: [^BP7]'
