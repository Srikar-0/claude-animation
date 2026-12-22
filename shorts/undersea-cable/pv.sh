#!/bin/zsh
# pv.sh <a:b:step> <cols>x<rows> [name] [width]   quick contact sheet -> build/pv<name>.png
n=${3:-A}; d=build/prev$n; rm -rf $d
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scene.py -- --frames $1 --scale 35 --out $d > build/log$n.txt 2>&1
grep -E "Error|Traceback|File .*scene|File .*world" build/log$n.txt | head; ls $d | wc -l
ffmpeg -y -v error -pattern_type glob -i "$d/*.jpg" -vf "scale=${4:-240}:-1,tile=$2" -frames:v 1 build/pv$n.png
