import sys
exec(open('/home/claude/mob/v12patch.py').read().replace("open(OUT,'w').write(s);print('ok',len(s))","exec(open('/home/claude/mob/v13real.py').read())\nOUT='/home/claude/Reel-Fortune-v13-preview.html'\nopen(OUT,'w').write(s);print('ok13',len(s))"))
