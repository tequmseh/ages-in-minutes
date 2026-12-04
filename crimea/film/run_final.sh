#!/bin/bash
# мастер 2560x1440, 60 fps: 13 глав в два потока, затем склейка без перекодирования
cd "$(dirname "$0")"; unset DRAFT; export AIM_LANG=ru
(for n in 0 2 4 6 8 10 12; do python3 build.py $n; done > flog_a.txt 2>&1) &
(for n in 1 3 5 7 9 11; do python3 build.py $n; done > flog_b.txt 2>&1) &
wait
for n in $(seq -w 0 12); do echo "file 'out_ru/ch$n.mp4'"; done > list_final.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i list_final.txt -c copy -movflags +faststart out_ru/crimea_master.mp4
# звук склейкой без перекодирования даёт щелчки до +3 dBFS на стыках: дорожка собирается из PCM, каждая глава обрезана по длине своего видео
rm -f /tmp/alist.txt; for n in $(seq -w 0 12); do vd=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 out_ru/ch$n.mp4); ffmpeg -v error -y -i out_ru/ch$n.mp4 -vn -af "atrim=0:$vd,apad=whole_dur=$vd" -c:a pcm_s16le -ar 48000 /tmp/b_$n.wav; echo "file '/tmp/b_$n.wav'" >> /tmp/alist.txt; done
ffmpeg -v error -y -f concat -safe 0 -i /tmp/alist.txt -c:a pcm_s16le /tmp/film.wav
ffmpeg -v error -y -i out_ru/crimea_master.mp4 -i /tmp/film.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest out_ru/crimea_master_fix.mp4
echo done >> flog_a.txt
