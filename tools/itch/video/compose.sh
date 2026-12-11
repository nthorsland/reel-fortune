#!/bin/bash
# compose.sh: builds the clips from frames in /tmp/cap/v and /tmp/cap/t plus /tmp/cap/music.wav
set -e
cd /tmp/cap; F=/tmp/cap/pix.ttf; O=/tmp/cap/out; mkdir -p $O
txt(){ # text, size, y, start, end, [color]
 local c=${6:-0xFFD44A}
 echo "drawtext=fontfile=$F:text='$1':fontsize=$2:fontcolor=$c:borderw=$(( $2/9 + 2 )):bordercolor=0x4A2812:x=(w-text_w)/2:y=$3:enable='between(t,$4,$5)':alpha='if(lt(t,$4+0.3),(t-$4)/0.3,if(gt(t,$5-0.3),($5-t)/0.3,1))'"
}
clip(){ # name startframe nframes filters dir
 ffmpeg -y -hide_banner -loglevel error -framerate 30 -start_number $2 -i $5/f%05d.png \
  -ss ${7:-0} -i music.wav -filter_complex "[0:v]$4,fade=t=in:st=0:d=0.4,format=yuv420p[v];[1:a]atrim=0:$(echo "$3/30"|bc -l),afade=t=in:d=0.6,afade=t=out:st=$(echo "$3/30-1.2"|bc -l):d=1.2,volume=${6:-1}[a]" \
  -map "[v]" -map "[a]" -frames:v $3 -c:v libx264 -crf 18 -preset slow -r 30 -c:a aac -b:a 192k -movflags +faststart -shortest $O/$1.mp4
}
VOL=$(cat vol.txt 2>/dev/null || echo 1)
# vertical: catch 0-449, sunset 450-899, islands 900-1349 (5 x 90)
clip reel-fortune-big-catch 0 450 "$(txt 'Reel Fortune' 110 150 0 15),$(txt 'EPIC  Northern Pike' 62 1500 1.5 5.4 0xFFFFFF),$(txt 'LEGENDARY  Golden Carp' 62 1500 5.9 9.8 0xFFFFFF),$(txt 'MYTHIC  Koi Spirit' 66 1500 10.3 15 0xFF9BE0),$(txt 'Free on itch.io' 64 1700 11 15 0xFFF6D8)" v $VOL 0
clip reel-fortune-sunset 450 450 "$(txt 'Cozy first-person fishing' 70 160 0.5 7),$(txt 'Reel Fortune' 120 160 8 15),$(txt 'Free in your browser on itch.io' 54 1700 9 15 0xFFF6D8)" v $VOL 15
clip reel-fortune-islands 0 450 "$(txt '7 islands to explore' 76 160 0 15),$(txt 'Blossom Cove' 80 1560 0.1 3 0xFFFFFF),$(txt 'Neon Reef' 80 1560 3 6 0xFFFFFF),$(txt 'Crystal Peaks' 80 1560 6 9 0xFFFFFF),$(txt 'Shroomlight Hollow' 76 1560 9 12 0xFFFFFF),$(txt 'Inferno Atoll' 80 1560 12 14.9 0xFFFFFF),$(txt 'Reel Fortune  free on itch.io' 56 1720 9 15 0xFFF6D8)" v3 $VOL 30
