// Drawing helpers shared with the 8AM ORB video: colours, easing, chrome headline lettering, forming candles.
var W=1920,H=1080,PUR='#C084FC',ORA='#F97316',YEL='#FDE047',WH='#F0EAFB',MUT='#9A8FB0',BG='#0A0710',GRN='#00FF88',RED='#FF4466',SKW=-0.1228;
function io(p){return p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2}
function fam(f){return f==='A'?'Anton':f==='M'?'JBM':'DMS'}
function cl(v,a,b){a=a==null?0:a;b=b==null?1:b;return v<a?a:v>b?b:v}
function seg(t,a,b){return cl((t-a)/(b-a))}
function eo(p){return 1-Math.pow(1-p,3)} function io(p){return p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2}
function lerp(a,b,p){return a+(b-a)*p}
function rng(s){return function(){s|=0;s=s+0x6D2B79F5|0;var t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function hexA(c,a){var n=parseInt(c.slice(1),16);return 'rgba('+(n>>16)+','+(n>>8&255)+','+(n&255)+','+a+')'}
function eb(p){var c=1.9;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)}
function mix(c,w,a){var n=parseInt(c.slice(1),16),r=n>>16,g=n>>8&255,b=n&255,m=w?255:0;return 'rgb('+Math.round(r+(m-r)*a)+','+Math.round(g+(m-g)*a)+','+Math.round(b+(m-b)*a)+')'}
function font(f,size){x.font=(f==='S'||f==='M'?'700 ':'')+size+'px '+fam(f)}
function fitSize(txt,f,size,maxW){font(f,size);var w=x.measureText(txt).width;return w>maxW?Math.floor(size*maxW/w):size}
function label(txt,cx,cy,f,size,color,align,alpha){font(f,size);x.textAlign=align||'center';x.textBaseline='middle';var ga=x.globalAlpha;x.globalAlpha=ga*(alpha==null?1:alpha);x.fillStyle=color;x.fillText(txt,cx,cy);x.globalAlpha=ga}
function rr(X,Y,w,h,r){x.beginPath();x.moveTo(X+r,Y);x.arcTo(X+w,Y,X+w,Y+h,r);x.arcTo(X+w,Y+h,X,Y+h,r);x.arcTo(X,Y+h,X,Y,r);x.arcTo(X,Y,X+w,Y,r);x.closePath()}
function ftLine(txt,t,t0,X,Yc,size,mode,col,align,o){o=o||{};if(t<t0)return 0;txt=String(txt).toUpperCase();size=fitSize(txt,'A',size,o.maxW||940);font('A',size);
 var ch=txt.split(''),ws=ch.map(function(c){return x.measureText(c).width}),sp=size*.005,tw=ws.reduce(function(a,b){return a+b+sp},0),x0=align==='right'?X-tw:align==='left'?X:X-tw/2,base=Yc+size*.36;
 var out=o.out!=null?seg(t,o.out,o.out+.16):0;if(out>=1)return tw;x.save();x.translate(0,base);x.transform(1,0,SKW,1,0,0);x.beginPath();x.rect(-200,-size*.94,W+400,size*1.02);x.clip();x.textAlign='left';x.textBaseline='alphabetic';
 var met=x.createLinearGradient(0,-size*.74,0,0);met.addColorStop(0,mix(col,1,.62));met.addColorStop(.38,mix(col,1,.12));met.addColorStop(.52,mix(col,0,.28));met.addColorStop(.62,col);met.addColorStop(1,mix(col,1,.35));
 var ph=((t-t0)*.62+.15)%1.5,gx=x0-tw*.3+ph*tw*1.6,gl=x.createLinearGradient(gx-size*.55,-size*.7,gx+size*.55,size*.1);gl.addColorStop(0,'rgba(255,248,225,0)');gl.addColorStop(.45,'rgba(255,248,225,.25)');gl.addColorStop(.5,'rgba(255,252,240,.95)');gl.addColorStop(.55,'rgba(255,248,225,.25)');gl.addColorStop(1,'rgba(255,248,225,0)');
 var px=x0;for(var i=0;i<ch.length;i++){var d=t-t0-i*(o.st==null?.022:o.st),p=cl(d/.34),e=1-Math.pow(1-p,4),dy=(1-e)*size*1.05-out*size*1.05;
  if(p>0&&ch[i]!==' '){if(mode==='o'){x.lineWidth=Math.max(2,size*.024);x.strokeStyle=col;x.strokeText(ch[i],px,dy);x.strokeStyle=gl;x.strokeText(ch[i],px,dy)}
   else{x.shadowColor=hexA(col,.45);x.shadowBlur=size*.12;x.fillStyle=met;x.fillText(ch[i],px,dy);x.shadowBlur=0;x.fillStyle=gl;x.fillText(ch[i],px,dy);x.lineWidth=Math.max(1,size*.008);x.strokeStyle=mix(col,1,.7);x.strokeText(ch[i],px,dy)}}px+=ws[i]+sp}
 x.restore();return tw}
function path(b,f){var up=b[3]>=b[0],e1=up?b[2]:b[1],e2=up?b[1]:b[2],s=function(p){return p*p*(3-2*p)};return f<.28?lerp(b[0],e1,s(f/.28)):f<.74?lerp(e1,e2,s((f-.28)/.46)):lerp(e2,b[3],s((f-.74)/.26))}
function part(b,f){if(f>=1)return b;var c=path(b,f),up=b[3]>=b[0],e1=up?b[2]:b[1],e2=up?b[1]:b[2],h=Math.max(b[0],c),l=Math.min(b[0],c);if(f>=.28){h=Math.max(h,e1);l=Math.min(l,e1)}if(f>=.74){h=Math.max(h,e2);l=Math.min(l,e2)}return[b[0],h,l,c]}
function burst(X,yy,col,t,t0,n,R){var q=seg(t,t0,t0+.55);if(q<=0||q>=1)return;var r=rng(Math.round(t0*100)+7);x.save();x.globalCompositeOperation='lighter';x.strokeStyle=col;x.lineCap='round';for(var i=0;i<n;i++){var a=r()*6.283,d=R*(.45+.55*r()),p=eo(q);x.globalAlpha=1-q;x.lineWidth=5*(1-q)+1;x.beginPath();x.moveTo(X+Math.cos(a)*d*p*.55,yy+Math.sin(a)*d*p*.55);x.lineTo(X+Math.cos(a)*d*p,yy+Math.sin(a)*d*p);x.stroke()}x.restore()}
