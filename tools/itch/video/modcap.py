#!/usr/bin/env python3
# Modern caption overlays (Inter) for the gameplay video. make(text,kind)-> (png path, w, h)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FD='/usr/share/fonts/opentype/inter/'
ACC=(255,196,72)
def font(n,s):return ImageFont.truetype(FD+n,s)
def pill(text,kicker=None,out='/tmp/cap/mc/x.png',align='left',fs=50):
    f=font('InterDisplay-SemiBold.otf',fs);fk=font('Inter-Bold.otf',20)
    tw=f.getbbox(text)[2];kw=fk.getbbox(kicker.upper())[2]+len(kicker)*3 if kicker else 0
    padx,pady=(34,22) if fs>=50 else (24,18);bar=6
    w=max(tw,kw)+padx*2+bar+14;h=(fs+18)+pady*2+(32 if kicker else 0)
    S=40;W,H=w+S*2,h+S*2
    im=Image.new('RGBA',(W,H),(0,0,0,0))
    sh=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(sh).rounded_rectangle([S,S+6,S+w,S+h+6],18,fill=(0,0,0,110))
    im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(14)))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle([S,S,S+w,S+h],18,fill=(14,20,32,178))
    d.rounded_rectangle([S+18,S+pady+4,S+18+bar,S+h-pady-4],3,fill=ACC+(255,))
    x=S+18+bar+20;y=S+pady-4
    if kicker:
        cx=x
        for ch in kicker.upper():d.text((cx,y+4),ch,font=fk,fill=ACC+(255,));cx+=fk.getbbox(ch)[2]+3
        y+=32
    d.text((x,y),text,font=f,fill=(255,255,255,255))
    im.save(out);return out,W,H,S
def title(text,sub,out):
    W,H=1920,420;im=Image.new('RGBA',(W,H),(0,0,0,0))
    f=font('InterDisplay-Black.otf',150);fs=font('Inter-Bold.otf',46)
    tw=f.getbbox(text)[2];sw=fs.getbbox(sub)[2]
    sh=Image.new('RGBA',(W,H),(0,0,0,0));ds=ImageDraw.Draw(sh)
    ds.text(((W-tw)//2,90+6),text,font=f,fill=(10,20,40,150));ds.text(((W-sw)//2,290+4),sub,font=fs,fill=(10,20,40,255))
    im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(10)));im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(4)))
    d=ImageDraw.Draw(im);d.text(((W-tw)//2,90),text,font=f,fill=(255,255,255,255))
    d.text(((W-sw)//2,290),sub,font=fs,fill=(255,236,190,255))
    im.save(out)
def endcard(bg,out):
    b=Image.open(bg).convert('RGB').resize((1920,1080)).filter(ImageFilter.GaussianBlur(18))
    ov=Image.new('RGBA',(1920,1080),(10,16,30,140));im=Image.alpha_composite(b.convert('RGBA'),ov)
    d=ImageDraw.Draw(im)
    def c(t,f,y,col):w=f.getbbox(t)[2];d.text(((1920-w)//2,y),t,font=f,fill=col)
    c('Reel Fortune',font('InterDisplay-Black.otf',140),300,(255,255,255))
    c('A cozy first-person fishing adventure',font('Inter-Medium.otf',40),490,(230,236,245))
    d.rounded_rectangle([960-330,600,960+330,690],45,fill=ACC)
    c('Play free in your browser',font('Inter-Bold.otf',40),620,(20,24,36))
    c('nthorsland.itch.io/reel-fortune',font('Inter-SemiBold.otf',38),740,(255,255,255))
    c('On computer or phone',font('Inter-Regular.otf',30),800,(200,210,225))
    im.convert('RGB').save(out)
