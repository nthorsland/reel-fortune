#!/bin/bash
set -e
cd /tmp/cap; rm -rf tr; mkdir tr; n=0
add(){ for i in $(seq $2 $3); do ln -s /tmp/cap/$1/f$(printf %05d $i).png tr/f$(printf %05d $n).png; n=$((n+1)); done; }
add t 0 149; add t2 0 149; add t 300 479; add t 480 719; add t2 150 299; add st 0 74; add t2 375 599
for i in $(seq 1 120); do ln -s /tmp/cap/end/end.png tr/f$(printf %05d $n).png; n=$((n+1)); done
echo frames $n
F=/tmp/cap/pix.ttf
txt(){ local c=${6:-0xFFD44A}; echo "drawtext=fontfile=$F:text='$1':fontsize=$2:fontcolor=$c:borderw=$(( $2/9 + 2 )):bordercolor=0x4A2812:x=(w-text_w)/2:y=$3:enable='between(t,$4,$5)':alpha='if(lt(t,$4+0.3),(t-$4)/0.3,if(gt(t,$5-0.3),($5-t)/0.3,1))'"; }
D=$(echo "$n/30"|bc -l)
VF="$(txt 'Reel Fortune' 150 120 0.4 4.8),$(txt 'Fish your way across seven islands' 64 900 5.2 9.8 0xFFFFFF),$(txt '56 fish to catch, from minnows to myths' 64 900 10.2 15.8 0xFFFFFF),$(txt 'Build the Starfall Ark before the Baron does' 62 900 16.2 23.8 0xFFFFFF)"
t=24; for nm in 'Neon Reef' 'Crystal Peaks' 'Shroomlight Hollow' 'Inferno Atoll' 'Verdant Tangle' 'Cinder Sea'; do VF="$VF,$(txt "$nm" 80 900 $t $(echo "$t+2.5"|bc))"; t=$(echo "$t+2.5"|bc); done
VF="$VF,fade=t=in:st=0:d=0.6,fade=t=out:st=$(echo "$D-0.8"|bc -l):d=0.8"
ffmpeg -y -hide_banner -loglevel error -framerate 30 -i tr/f%05d.png -i music.wav -filter_complex "[0:v]$VF,format=yuv420p[v];[1:a]atrim=0:$D,afade=t=in:d=0.8,afade=t=out:st=$(echo "$D-2"|bc -l):d=2[a]" -map "[v]" -map "[a]" -frames:v $n -c:v libx264 -crf 18 -preset slow -r 30 -c:a aac -b:a 192k -movflags +faststart out/reel-fortune-trailer.mp4
