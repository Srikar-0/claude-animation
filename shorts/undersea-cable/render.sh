#!/bin/zsh
# Full render: two processes (faster than one or three on an 8 GB M2), resumable, then sound + captions + encode.
cd "${0:a:h}"; B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b --factory-startup -P scene.py -- --frames 0:3540 > build/r1.txt 2>&1 &
$B -b --factory-startup -P scene.py -- --frames 3540:7080 > build/r2.txt 2>&1 &
wait
n=$(ls build/frames | wc -l); echo frames $n; [[ $n -eq 7080 ]] || exit 1
../../../.venv/bin/python -I finish.py
