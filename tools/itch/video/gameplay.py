#!/usr/bin/env python3
# Builds the combined gameplay video from frames in <dir> (shots.jsonl lists the scenes)
import json,subprocess,sys,os
D=sys.argv[1] if len(sys.argv)>1 else '/tmp/cap/gf'; OUT=sys.argv[2] if len(sys.argv)>2 else '/tmp/cap/out/reel-fortune-gameplay.mp4'
F='/tmp/cap/pix.ttf'; X=0.5  # crossfade seconds
shots=[json.loads(l) for l in open(D+'/shots.jsonl')]
shots=[s for s in shots if s['dur']>0.1]
seg=[]
def esc(t):return t.replace("'","’").replace(':','\\:')
for k,s in enumerate(shots):
    cap=s['cap'];cap=s['isl'] if cap=='@isl' else cap
    n=round(s['dur']*30);d=n/30
    big=(k==0)
    y='h*0.12' if big else 'h-170'
    size=130 if big else 64
    col='0xFFD44A' if big else '0xFFFFFF'
    vf=(f"drawtext=fontfile={F}:text='{esc(cap)}':fontsize={size}:fontcolor={col}:borderw={size//9+3}:bordercolor=0x4A2812:x=(w-text_w)/2:y={y}:"
        f"alpha='if(lt(t,0.5),t/0.5,if(gt(t,{d-0.6:.2f}),max(0,({d-0.1:.2f}-t)/0.5),1))'")
    o=f'/tmp/cap/seg_{k:02d}.mp4';seg.append((o,d))
    subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-framerate','30','-start_number',str(s['start']),'-i',f'{D}/f%05d.png','-frames:v',str(n),
      '-vf',vf+',scale=1920:1080,format=yuv420p','-c:v','libx264','-crf','16','-preset','medium','-r','30',o],check=True)
# end card
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-loop','1','-i','/tmp/cap/end/end.png','-t','4.5','-vf','scale=1920:1080,format=yuv420p','-c:v','libx264','-crf','16','-r','30','/tmp/cap/seg_end.mp4'],check=True)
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
