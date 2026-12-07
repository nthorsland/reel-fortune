/* ================= SPRITES: detailed pixel-art fish (32x18) with shading, scales, fins, glow ================= */
const FW=32,FH=18;
const EYE={fish:[5,8],round:[5,8],long:[3,8],ray:[6,8],whale:[5,9],squid:[14,8],eel:[4,8],angler:[6,8],shark:[5,9]};
const _h2=(x,y)=>{const s=Math.sin(x*12.9898+y*78.233)*43758.5453;return s-Math.floor(s)};
function fishMask(sh,X,Y){const cy=9;let e;
  if(sh=='fish'){e=((X-14)/10.5)**2+((Y-cy)/(Y<cy?5:5.4))**2;if(e<=1)return 1;
    if(X>23.5&&X<31.5&&Math.abs(Y-cy)<=(X-23.5)*.95+.6&&!(X>28&&Math.abs(Y-cy)<(X-28)*.75))return 2;
    if(X>8&&X<18&&Y<cy-4&&Y>cy-7.6+(X-8)*.3)return 2;if(X>12&&X<16.5&&Y>cy+4.6&&Y<cy+6.8-(X-12)*.35)return 2;return 0}
  if(sh=='round'){e=((X-13)/9)**2+((Y-cy)/6.8)**2;if(e<=1)return 1;if(X>21&&X<28&&Math.abs(Y-cy)<=(X-21)*.9+.5)return 2;
    if(X>10&&X<16&&Y<cy-6&&Y>cy-8.2+(X-10)*.2)return 2;if(X>12&&X<17&&Y>cy+6&&Y<cy+8)return 2;return 0}
  if(sh=='long'){e=((X-15)/13.5)**2+((Y-cy)/3.4)**2;if(e<=1)return 1;if(X>27&&X<32&&Math.abs(Y-cy)<=(X-27)*1.3+.4)return 2;
    if(X>13&&X<24&&Y<cy-3&&Y>cy-4.8)return 2;if(X>18&&X<23&&Y>cy+3&&Y<cy+4.6)return 2;return 0}
  if(sh=='ray'){if(Math.abs(X-13)/11+Math.abs(Y-cy)/7.6<=1)return 1;if(X>23&&X<32&&Math.abs(Y-cy)<.7)return 2;return 0}
  if(sh=='whale'){e=((X-14)/12.5)**2+((Y-cy-.5)/(Y<cy?4.8:6))**2;if(e<=1)return 1;
    if(X>25&&X<31.6&&Math.abs(Y-(cy-1.5-(X-25)*.7))<=(X-25)*.55+.6)return 2;if(X>9&&X<14&&Y>cy+4&&Y<cy+7.5-(X-9)*.4)return 2;return 0}
  if(sh=='squid'){e=((X-20)/9)**2+((Y-cy)/4.6)**2;if(X>11&&e<=1)return 1;if(X>=27&&X<32&&Math.abs(Y-cy)<=(32-X)*1.4+.6)return 2;
    if(X<12.5&&X>0)for(const k of[-3,-1.2,1.2,3])if(Math.abs(Y-(cy+k*(.45+(12.5-X)/11)+Math.sin(X*.9+k)*.9))<.8)return 2;return 0}
  if(sh=='eel'){const c=cy+Math.sin(X*.33+.5)*2.4,th=X<6?1.6+X*.35:Math.max(.6,3.4-(X-6)*.1);if(X>1&&X<31&&Math.abs(Y-c)<=th)return 1;
    if(X>6&&X<30&&Y<c-th&&Y>c-th-1.3)return 2;return 0}
  if(sh=='angler'){e=((X-12)/9.5)**2+((Y-cy-1)/6.8)**2;if(e<=1){if(X<6&&Y>cy+.5&&Y<cy+2.6)return 3;return 1}
    if(X>20.5&&X<27&&Math.abs(Y-cy-1)<=(X-20.5)*.85+.6)return 2;
    if(Math.hypot(X-4,Y-2)<1.6)return 4;if(X>4&&X<10&&Math.abs(Y-(2+(X-4)*.75))<.6)return 2;return 0}
  if(sh=='shark'){e=((X-14)/12.5)**2+((Y-cy-.5)/4.4)**2;if(e<=1)return 1;
    if(X>11&&X<18&&Y<cy-3.6&&Y>cy-3.6-(X-11)*1.0&&Y>cy-3.6-(18-X)*1.4)return 2;
    if(X>24&&X<31.5&&((Y<cy&&Y>cy-(X-24)*1.1&&Y<cy+.5)||(Y>=cy&&Y<cy+(X-24)*.55)))return 2;if(X>10&&X<15&&Y>cy+4.4&&Y<cy+7-(X-10)*.5)return 2;return 0}
  return 0}
const LT=(c,t)=>c[0]=='#'?mix(c,'#ffffff',t):c,DK=(c,t)=>c[0]=='#'?dk(c,t):'#1a1426';
function grid(d){const sh=d[2],body=d[3],belly=d[4],acc=d[5],pat=d[6],rar=d[1],cy=9,g=[],m=(x,y)=>x<0||y<0||x>=FW||y>=FH?0:fishMask(sh,x+.5,y+.5);
  const ys={};for(let x=0;x<FW;x++){let t=-1,b=-1;for(let y=0;y<FH;y++)if(m(x,y)==1){if(t<0)t=y;b=y}ys[x]=[t,b]}
  for(let y=0;y<FH;y++){const row=[];for(let x=0;x<FW;x++){const k=m(x,y);
      if(!k){let c=null;if(rar>=3&&!m(x,y)){let n=0;for(const[dx,dy]of[[1,0],[-1,0],[0,1],[0,-1]])if(m(x+dx,y+dy))n++;
          if(n)c=rar>=5?`hsla(${(x*18+y*9)%360},95%,65%,.55)`:rar==4?'rgba(255,214,90,.5)':'rgba(190,120,255,.38)'}
        if(pat=='flame'&&!c){const[t]=ys[x]||[-1];if(t>0&&y<t&&y>=t-1-Math.floor(_h2(x,1)*3)&&x%2==0)c=_h2(x,y)<.5?acc:'#ffd23f'}
        row.push(c);continue}
      const edge=!m(x-1,y)||!m(x+1,y)||!m(x,y-1)||!m(x,y+1);let c;
      if(k==4)c=_h2(x,y)<.5?'#fff6b0':acc;else if(k==3)c=(x+y)%2?'#f4f4f4':'#1a0a0a';
      else if(k==2){c=pat=='rainbow'?`hsl(${(x*14)%360} 80% 55%)`:dk(body,.18);if((x+y)%3==0)c=DK(c,.25);if(pat=='flame'&&_h2(x,y)<.3)c=acc}
      else{const[t,b]=ys[x],v=b>t?(y-t)/(b-t):.5;
        c=v>.62?belly:body;if(pat=='rainbow')c=`hsl(${(x*12+y*4)%360} 85% ${v>.62?72:58}%)`;
        if(v<.2)c=LT(c,.22);else if(v<.34)c=LT(c,.1);if(v>.88)c=DK(c,.18);
        if(pat=='stripe'&&x>6&&x%5<2&&v<.8)c=acc;
        if(pat=='spot'&&_h2(Math.floor(x/2),Math.floor(y/2))<.18&&v<.85)c=(x+y)%2?acc:mix(acc,'#ffffff',.3);
        if(pat=='scale'&&v>.12&&v<.8&&((x+(y%2)*2)%4==0))c=DK(c,.16);
        if(pat=='glow'){if(Math.abs(v-.5)<.09&&x%3==0)c=acc;else if(_h2(x,y)<.06)c=mix(acc,'#ffffff',.4)}
        if(pat=='flame'){if(_h2(x*3,y)<.1)c=acc;if(v>.55)c=mix(belly,'#ffd23f',_h2(x,y)*.5)}
        if(Math.abs(v-.5)<.07&&x>8&&x<FW-8&&pat!='stripe'&&pat!='glow')c=DK(c,.08)}
      if(edge&&k!=4&&k!=3)c=c.startsWith('hsl')?'#1a1426':DK(c,.55);row.push(c)}g.push(row)}
  const[ex,ey]=EYE[sh]||[5,8],put=(x,y,c)=>{if(g[y]&&g[y][x]!=null&&m(x,y))g[y][x]=c};
  put(ex-1,ey,'#1a1414');put(ex+1,ey,'#1a1414');put(ex,ey-1,'#1a1414');put(ex,ey+1,'#1a1414');put(ex,ey,rar>=4?acc:'#ffffff');put(ex+1,ey,'#0a0a0a');put(ex-1,ey-1,'#ffffff');
  if(sh!='ray'&&sh!='squid')for(let dy=-2;dy<=2;dy++)if(m(ex+3,ey+dy)&&Math.abs(dy)<3)put(ex+3+(Math.abs(dy)==2?-1:0),ey+dy,dk(body,.32));
  if(sh=='shark')for(const o of[5,6,7])for(let dy=-1;dy<=1;dy++)put(ex+o,ey+dy+1,dk(body,.35));
  if(rar>=4)for(let k=0;k<(rar==5?7:4);k++){const x=Math.floor(_h2(k,rar)*FW),y=Math.floor(_h2(rar,k)*FH);if(!m(x,y)&&g[y])g[y][x]=rar==5?'#ffffff':'#fff6b0'}
  return g}
function toCanvas(g,sil){const H=g.length,W=g[0].length,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');
  g.forEach((row,y)=>row.forEach((col,xx)=>{if(!col)return;if(sil&&(col.startsWith('rgba')||col.startsWith('hsla')))return;x.fillStyle=sil?'#07050b':col;x.fillRect(xx,y,1,1)}));return c}
