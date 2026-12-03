#!/bin/bash
# Persia RU: открытие (ch00) и хвост 15 с (ch13) на мастер-настройках; usage: final_extra_ru.sh 00|13
# Голос — цепочка Месопотамии (усиление до −14 LUFS + лимитер), музыка — тот же монтаж Weight of Silence, что в английском, растянутый под 72 с.
cd "$(dirname "$0")"; mkdir -p out_ru
ENC="-c:v libx264 -crf 14 -preset ${PRESET:-medium} -profile:v high -bf 2 -g 60 -r 60 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart"
M=../music/coldopen_weight_of_silence.wav
if [ "$1" = 00 ]; then
  VO=vo_ru/00.mp3; D=72.2
  G=$(python3 -c "import sys;sys.argv=['x'];sys.path.insert(0,'.');import build_ru as B;print(round(B.voice_gain('$VO'),2))")
  TP=$(python3 -c "print(round(67.0/$D,4))")          # EN music edit (0-59 + 63.95-75) as used under the 67 s English open, slowed to 72.2 s: the title hit lands on the Russian title (69.0 s)
  ffmpeg -v error -y -i ../coldopen/gfx_ru.mp4 -i $VO -i $M -i $M -filter_complex "[0:v]scale=2560:1440:flags=lanczos,setsar=1,format=yuv420p[v];[1:a]volume=${G}dB,aresample=48000,alimiter=limit=0.8:level=disabled:attack=3:release=60[vo];[2:a]atrim=0:59.0,asetpts=PTS-STARTPTS[m1];[3:a]atrim=63.95:75,asetpts=PTS-STARTPTS[m2];[m1][m2]acrossfade=d=0.12:c1=tri:c2=tri,aresample=48000,atempo=$TP,volume=-13dB,adelay=200:all=1,afade=t=in:d=0.4,afade=t=out:st=$(python3 -c "print($D-1.7)"):d=1.6[mu];[vo][mu]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.84:level=disabled,aformat=channel_layouts=stereo[a]" -map "[v]" -map "[a]" $ENC -t $D out_ru/ch00.tmp.mp4 && mv out_ru/ch00.tmp.mp4 out_ru/ch00.mp4
else
  ffmpeg -v error -y -loop 1 -framerate 60 -t 15 -i tail_ru.png -ss 76.6 -t 15 -i $M -filter_complex "[0:v]fade=t=in:st=0:d=0.8,fade=t=out:st=14:d=1,scale=2560:1440:flags=lanczos,setsar=1,format=yuv420p[v];[1:a]aresample=48000,volume=-13dB,afade=t=in:d=1.5,afade=t=out:st=12.5:d=2.5,aformat=channel_layouts=stereo[a]" -map "[v]" -map "[a]" $ENC -t 15.0 out_ru/ch13.tmp.mp4 && mv out_ru/ch13.tmp.mp4 out_ru/ch13.mp4
fi
