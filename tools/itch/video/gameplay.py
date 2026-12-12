#!/usr/bin/env python3
# Builds the combined gameplay video from frames in <dir> (shots.jsonl lists the scenes)
import json,subprocess,sys,os
D=sys.argv[1] if len(sys.argv)>1 else '/tmp/cap/gf'; OUT=sys.argv[2] if len(sys.argv)>2 else '/tmp/cap/out/reel-fortune-gameplay.mp4'
F='/tmp/cap/pix.ttf'; X=0.5  # crossfade seconds
shots=[json.loads(l) for l in open(D+'/shots.jsonl')]
shots=[s for s in shots if s['dur']>0.1]
seg=[]
sys.path.insert(0,'/tmp/cap');import modcap
POS={'gil':'r','fish':'l','sell':'r','shop':'r','boats':'r','drive':'bl','slots':'r','ark':'bl'}
ISN=['Neon Reef','Crystal Peaks','Inferno Atoll','Shroomlight Hollow','Verdant Tangle','Cinder Sea']
for k,s in enumerate(shots):
    cap=s['cap'];cap=s['isl'] if cap=='@isl' else cap
    n=round(s['dur']*30);d=n/30
    png=f'/tmp/cap/mc/c{k:02d}.png'
    if k==0:
        modcap.title('Reel Fortune','A cozy first-person fishing adventure',png);x,y=0,40
    else:
        kick=None
        if s['name'].startswith('isl'):kick=f"Island {int(s['name'][3:])+1} of 7"
        p=POS.get(s['name'],'bl')
        _,W,H,S=modcap.pill(cap,kick,png,fs=40 if p=='r' else 50)
        if p=='bl':x,y=56-S,1080-70-(H-2*S)-S
        elif p=='l':x,y=56-S,470-S
        else:x,y=1920-30-(W-S),520-S;print(s['name'],'left edge',1920-30-(W-2*S))
    fi,fo=(0.35,max(0.5,d-0.85))
    fc=(f"[1:v]format=rgba,fade=t=in:st={fi}:d=0.4:alpha=1,fade=t=out:st={fo:.2f}:d=0.4:alpha=1[c];"
        f"[0:v]scale=1920:1080[b];[b][c]overlay={x}:{y}:shortest=1,format=yuv420p[o]")
    o=f'/tmp/cap/seg_{k:02d}.mp4';seg.append((o,d))
    subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-framerate','30','-start_number',str(s['start']),'-i',f'{D}/f%05d.png',
      '-loop','1','-framerate','30','-i',png,'-frames:v',str(n),'-filter_complex',fc,'-map','[o]','-c:v','libx264','-crf','16','-preset','medium','-r','30',o],check=True)
modcap.endcard(f"{D}/f{shots[-1]['start']-200:05d}.png" if False else '/tmp/cap/mc/endbg.png','/tmp/cap/mc/end.png')
# end card
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-loop','1','-i','/tmp/cap/mc/end.png','-t','4.5','-vf','scale=1920:1080,format=yuv420p','-c:v','libx264','-crf','16','-r','30','/tmp/cap/seg_end.mp4'],check=True)
seg.append(('/tmp/cap/seg_end.mp4',4.5))
inp=[];fc=[];off=0;prev='[0:v]'
for i,(o,d) in enumerate(seg):inp+=['-i',o]
total=seg[0][1]
for i in range(1,len(seg)):
    off=total-X;lab=f'[v{i}]'
    fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={X}:offset={off:.3f}{lab}");prev=lab;total=total+seg[i][1]-X
fc.append(f"{prev}fade=t=in:st=0:d=0.6,fade=t=out:st={total-0.8:.2f}:d=0.8[vout]")
fc.append(f"[{len(seg)}:a]atrim=0:{total:.2f},afade=t=in:d=0.8,afade=t=out:st={total-2:.2f}:d=2[aout]")
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error',*inp,'-i','/tmp/cap/music_long.wav','-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]',
  '-c:v','libx264','-crf','18','-preset','slow','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],check=True)
print('total',round(total,2),'s ->',OUT)
