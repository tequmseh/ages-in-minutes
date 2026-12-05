#!/bin/bash
# холодное открытие русской версии (ch00): ../coldopen/gfx_ru.mp4 + vo_ru/vo00.wav + музыка открытия, растянутая на 6 % (предел). DRAFT=1 — 1080p быстро
cd "$(dirname "$0")"; OD=out_ru; SZ=2560:1440; CRF=14; PR=${PRESET:-medium}
if [ -n "$DRAFT" ]; then OD=out_draft_ru; SZ=1920:1080; CRF=21; PR=veryfast; fi
mkdir -p $OD
ENC="-c:v libx264 -crf $CRF -preset $PR -profile:v high -bf 2 -g 60 -r 60 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart"
M=../music/coldopen_the_raid_begins.wav; VO=../vo_ru/vo00.wav; D=54.0
G=$(python3 -c "import build; print(f'{build.voice_gain(\"$VO\"):.2f}')")
# музыка 49,0 с × 1/0,94 = 52,1 с: несёт заставку, гаснет к «Давайте разбираться»; ~14 дБ под голосом
ffmpeg -v error -y -i ../coldopen/gfx_ru.mp4 -i $VO -i $M -filter_complex "[0:v]scale=$SZ:flags=lanczos,setsar=1,format=yuv420p[v];[1:a]volume=${G}dB,aresample=48000,alimiter=limit=0.8:level=disabled:attack=3:release=60[vo];[2:a]aresample=48000,atempo=0.94,volume=${MUS:--11.5}dB,afade=t=in:d=0.3,afade=t=out:st=50.4:d=1.7[mu];[vo][mu]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.76:level=disabled,aformat=channel_layouts=stereo[a]" -map "[v]" -map "[a]" $ENC -t $D $OD/ch00.tmp.mp4 && mv $OD/ch00.tmp.mp4 $OD/ch00.mp4
