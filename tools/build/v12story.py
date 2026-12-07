# ================= STORY v4: The Starfall Ark =================
i=s.find('const PAGES=[');j=s.find("rw:{$:50000}}];",i)+len("rw:{$:50000}}];")
assert i>0 and j>i
s=s[:i]+open('/home/claude/mob/story12.js').read()+s[j:]
a=s.find('/* ================= STORY SCENES');k="{const _t=tickWorld;tickWorld=function(dt){_t(dt);storyTick(dt)}}";b=s.find(k,a)+len(k)
assert a>0 and b>a
s=s[:a]+open('/home/claude/mob/scenes12.js').read()+'\n'+open('/home/claude/mob/cine12.js').read()+'\n'+open('/home/claude/mob/story12eng.js').read()+s[b:]
R("return{v:1,story:3,money:20,","return{v:1,story:4,money:20,")
a=s.find("if(S&&S.story!==3){");b=s.find("if(TOUCH)goFull();",a)
s=s[:a]+"if(S&&S.story!==4){const had=S.q>0||S.qs!='offer';S.story=4;S.q=0;S.qs='offer';S.qp={n:0};S.pages=[];if(S.dig&&S.dig.story)S.dig=null;if(had)setTimeout(()=>msg('A BRAND NEW STORY<br>Talk to Old Gil','#ffd23f',3400),1200)}"+s[b:]
R("<p>The Tide Lantern on Blossom Cove has gone dark, and its keeper Arlo vanished while gathering the five Tide Gems that light it. You've just stepped off the ferry as the new keeper's apprentice, with a borrowed twig rod and $20 in your pocket.</p>",
  "<p>Tonight a star falls into the sea beyond the charts, and the richest man on the water wants it for his collection. You've just stepped off the ferry at Blossom Cove with a borrowed twig rod and $20 in your pocket. Build the legendary Starfall Ark one piece at a time, from the jungle to the lava sea, and get there first.</p>")
R('"Arlo and I used to race to the dock every morning. He always won.","That lantern up on the cliff used to light the whole bay."','"I saw a falling star once, as a boy. Never forgot it.","That lighthouse up on the hill has the best view of the sea."')
R('"Every island pays more for its fish. Neon Reef pays two and a half times."','"Every island pays more for its fish. The far ones pay a fortune.","My grandmother built boats that could sail anywhere. Anywhere."')
R("arlo:{n:'Keeper Arlo',","arlo:{n:'Arlo',")
R('idle:["Never nap under a glowing mushroom. Trust me.","The lantern\'s light reaches every island. Can you feel it?","I\'ll still buy fish. Old habits."]','idle:["The stars move, if you watch long enough.","Down here the mushrooms are my stars. They make terrible company.","I\'ll buy fish. Stargazing doesn\'t pay."]')

R("  const shadows=[];let guard=0;","  const arkSp=i==0?arkReserve({get,set,w,h,houses,npcs,boat,props:[],trees:[]}):null,siteSp=i==5?siteReserve({get,set,w,h,houses,npcs,boat},I.cx+5,I.cy-4,6,4):i==6?siteReserve({get,set,w,h,houses,npcs,boat},I.cx+4,I.cy+2,5,2):null;\n  const shadows=[];let guard=0;")
R("boat,spawn:{x:I.cx*TS+8,y:(dockTop+1)*TS+12},shadows}}","boat,arkSp,siteSp,spawn:{x:I.cx*TS+8,y:(dockTop+1)*TS+12},shadows}}")
R("if(Math.hypot(x+.5-W.boatPos.x,z+.5-W.boatPos.z)<5||","if(Math.hypot(x+.5-W.boatPos.x,z+.5-W.boatPos.z)<5||(W.arkSp&&Math.hypot(x+.5-W.arkSp.x,z+.5-W.arkSp.z)<4.8)||(W.siteSp&&Math.hypot(x+.5-W.siteSp.x,z+.5-W.siteSp.z)<4.5)||")

R("R3.render(scene,camera);requestAnimationFrame(gameFrame)}","renderMain();requestAnimationFrame(gameFrame)}")
