#!/bin/bash
# Persia RU: все главы мастером, открытие, хвост, склейка. Главы ждут свои карты (build_ru.py).
cd "$(dirname "$0")"
python3 build_ru.py 1 3 5 7 9 11 > log_ru_a.txt 2>&1 & A=$!
python3 build_ru.py 2 6 8 10 12 4 > log_ru_b.txt 2>&1 & B=$!
wait $A || exit 1; wait $B || exit 1
until [ -f ../maps/out_ru/00_cold_open.mp4 ] && ! pgrep -f "render .*00_cold_open" >/dev/null; do sleep 20; done
( cd ../coldopen && AIM_LANG=ru python3 coldopen.py render ) || exit 1
./final_extra_ru.sh 00 && ./final_extra_ru.sh 13 || exit 1
for i in $(seq -w 0 13); do echo "file 'out_ru/ch$i.mp4'"; done > list_final_ru.txt
ffmpeg -v error -y -f concat -safe 0 -i list_final_ru.txt -c copy -movflags +faststart out_ru/Persia_RU_1440p60.tmp.mp4 && mv out_ru/Persia_RU_1440p60.tmp.mp4 out_ru/Persia_RU_1440p60.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 out_ru/Persia_RU_1440p60.mp4
