import sys
SRC='/home/claude/Reel-Fortune-v11.html';OUT='/home/claude/Reel-Fortune-v12.html'
s=open(SRC).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'count {c} != {n} for: {a[:90]}')
    s=s.replace(a,b)
def between(a,b,new):
    global s
    i=s.find(a);j=s.find(b,i)
    if i<0 or j<0: sys.exit('marker missing '+a[:40])
    s=s[:i]+new+'\n'+s[j:]
exec(open('/home/claude/mob/v12isl.py').read())
between('/* ================= SPRITES ================= */','const asc=(rows,map)=>',open('/home/claude/mob/fishpx12.js').read())
import os
exec(open('/home/claude/mob/v12fix.py').read())
if os.path.exists('/home/claude/mob/v12story.py') and '--nostory' not in sys.argv: exec(open('/home/claude/mob/v12story.py').read())
open(OUT,'w').write(s);print('ok',len(s))
