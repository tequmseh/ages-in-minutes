#!/bin/bash
# мастер русской версии: открытие + 12 глав в два потока, 2560x1440 crf 14, затем склейка без перекодирования
cd "$(dirname "$0")"; export AIM_LANG=ru
(bash final_extra_ru.sh; for c in 1 3 5 7 9 11; do python3 build.py $c; done) > log_ru_a.txt 2>&1 &
(for c in 2 4 6 8 10 12; do python3 build.py $c; done) > log_ru_b.txt 2>&1 &
wait
for n in $(seq -w 0 12); do echo "file 'out_ru/ch$n.mp4'"; done > list_ru.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i list_ru.txt -c copy -movflags +faststart out_ru/vikings_ru_master.mp4 && echo done >> log_ru_a.txt
