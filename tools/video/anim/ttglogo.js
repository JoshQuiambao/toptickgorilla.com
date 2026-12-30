// High-res TopTickGorilla logo: gorilla + laptop fill the circle, torso runs off the bottom (no flat cut)
var O='#F97316',O2='#C2570F',O3='#FF9A4D';
var TORSO=new Path2D('M15.4 38 C13.8 34 13.8 30.4 15 27.4 L12.4 18.4 C11.4 13.6 13.6 10 18.2 9.4 C21.2 9 23.8 10.2 25.2 12.2 C28.8 13.8 30.8 17 30 20.8 C29.4 23.2 27.4 24.8 25.6 25.4 C24.8 26.6 24.8 28 25.2 29 C29.2 29.2 33.2 30.6 34.2 33.4 C34.9 36 35 46 35.2 70 L14.4 70 C14.6 52 15 43 15.4 38 Z');
var HEAD=new Path2D('M22.4 11.4 C22.2 7.6 24.2 4.6 27.2 4.4 C29.4 4.3 30.9 5.6 31.4 7.4 C32.8 7.8 33.5 9 33.1 10.2 C34.3 11 34.9 12.4 34.5 13.8 C34.1 15.2 32.6 15.9 31.1 15.7 C29.4 16.6 26.4 16.2 24.8 15 Z');
function drawLogo(x,cx,cy,R,opt){opt=opt||{};var s=R/24.5;
 function limb(x1,y1,qx,qy,x2,y2,w,c){x.strokeStyle=c;x.lineWidth=w;x.lineCap='round';x.beginPath();x.moveTo(x1,y1);x.quadraticCurveTo(qx,qy,x2,y2);x.stroke()}
 function arm(sx,sy,ex,ey,hx,hy,c,w){limb(sx,sy,(sx+ex)/2,(sy+ey)/2,ex,ey,w,c);limb(ex,ey,ex+(hx-ex)*.35,ey+(hy-ey)*.35-.5,hx,hy,w*.78,c);limb(ex,ey,ex+(hx-ex)*.25,ey+(hy-ey)*.25-.3,ex+(hx-ex)*.5,ey+(hy-ey)*.5,w*1.12,c);x.fillStyle=c;x.beginPath();x.arc(ex,ey,w*.52,0,7);x.fill();x.beginPath();x.arc(hx,hy,w*.5,0,7);x.fill()}
 function ln(x1,y1,qx,qy,x2,y2,w){x.strokeStyle='rgba(120,40,0,.55)';x.lineWidth=w;x.lineCap='round';x.beginPath();x.moveTo(x1,y1);x.quadraticCurveTo(qx,qy,x2,y2);x.stroke()}
 // outer glow
 x.save();x.shadowColor=opt.glow||'rgba(249,115,22,.85)';x.shadowBlur=R*.45;x.fillStyle='#07040c';x.beginPath();x.arc(cx,cy,R*1.06,0,7);x.fill();x.restore();
 // inner bg
 x.save();x.beginPath();x.arc(cx,cy,R,0,7);x.clip();
 var bg=x.createRadialGradient(cx+R*.35,cy-R*.1,0,cx,cy,R*1.1);bg.addColorStop(0,'#2a1650');bg.addColorStop(.55,'#130b22');bg.addColorStop(1,'#07040c');x.fillStyle=bg;x.fillRect(cx-R,cy-R,2*R,2*R);
 // faint chart behind
 x.globalAlpha=.22;var px=cx-R,py=cy-R*.25,v=0;x.strokeStyle='#C084FC';x.lineWidth=R*.012;
 for(var i=0;i<26;i++){var X=cx-R+i*(2*R/26)+R*.02,o=v;v+=Math.sin(i*1.7)*R*.06-R*.012;var hi=Math.min(o,v)-R*.03,lo=Math.max(o,v)+R*.03;x.fillStyle=v<o?'#F97316':'#C084FC';x.fillRect(X,cy-R*.45+Math.min(o,v),R*.035,Math.max(R*.01,Math.abs(v-o)));x.beginPath();x.moveTo(X+R*.0175,cy-R*.45+hi);x.lineTo(X+R*.0175,cy-R*.45+lo);x.stroke()}
 x.globalAlpha=1;
 x.translate(cx,cy);x.scale(s,s);x.translate(-36.4,-23.6);
 // screen light cone onto gorilla
 var cone=x.createRadialGradient(57,20,0,57,20,34);cone.addColorStop(0,'rgba(192,132,252,.45)');cone.addColorStop(1,'rgba(192,132,252,0)');x.fillStyle=cone;x.fillRect(10,-10,70,80);
 // desk + laptop (behind the body, so he sits pulled up to it)
 var dg=x.createLinearGradient(0,31,0,70);dg.addColorStop(0,'#3A2E55');dg.addColorStop(.06,'#221a36');dg.addColorStop(1,'#0c0816');x.fillStyle=dg;x.fillRect(28,31.4,62,50);
 x.fillStyle='#5b4a85';x.fillRect(28,31.1,62,.5);
 x.fillStyle='#4A3C6A';x.fillRect(35,29.4,21,2);x.fillStyle='#6d5a9c';x.fillRect(35,29.4,21,.5);
 x.save();x.translate(56,30.4);x.rotate(-1.38);x.fillStyle='#4A3C6A';x.fillRect(0,-1.8,20,2);x.shadowColor='rgba(192,132,252,.9)';x.shadowBlur=4;x.fillStyle='#d9b8ff';x.fillRect(1,-1.95,18,.5);x.restore();
 // back arm
 arm(20,15,25.5,23.6,36.6,27.2,O2,4.6);
 var gb=x.createLinearGradient(12,4,40,64);gb.addColorStop(0,O3);gb.addColorStop(.45,O);gb.addColorStop(1,'#A8410A');x.fillStyle=gb;x.fill(TORSO);x.fill(HEAD);x.beginPath();x.arc(22.6,15.4,5,0,7);x.fill();
 // screen light wash on the side facing the laptop
 var wash=x.createRadialGradient(54,22,4,54,22,30);wash.addColorStop(0,'rgba(200,150,255,.6)');wash.addColorStop(1,'rgba(200,150,255,0)');
 [TORSO,HEAD].forEach(function(p){x.save();x.clip(p);x.fillStyle=wash;x.fillRect(10,0,40,70);x.restore()});
 ln(25.6,25.2,28.2,23.4,29.2,19.6,.7);ln(16.4,29.2,21,28.4,25.2,29,.7);ln(17.8,11,20.4,12.2,21.4,10.6,.7);
 x.fillStyle='#FFE2C4';x.beginPath();x.arc(31.2,9.3,.45,0,7);x.fill();
 // front arm
 arm(23.6,16.6,28.6,24.2,40,27.4,O,5.4);ln(24.6,19.6,26.8,20.6,27.6,23,.6);
 // knuckle highlight
 x.fillStyle='rgba(255,210,170,.5)';x.beginPath();x.arc(40.6,26.6,.9,0,7);x.fill();
 x.restore();
 // ring
 var ring=x.createLinearGradient(cx-R,cy-R,cx+R,cy+R);ring.addColorStop(0,opt.r1||'#F97316');ring.addColorStop(1,opt.r2||'#C084FC');
 x.save();x.shadowColor='rgba(249,115,22,.9)';x.shadowBlur=R*.12;x.lineWidth=R*.055;x.strokeStyle=ring;x.beginPath();x.arc(cx,cy,R*1.02,0,7);x.stroke();x.restore();
 x.lineWidth=R*.012;x.strokeStyle='rgba(255,255,255,.35)';x.beginPath();x.arc(cx,cy,R*1.065,0,7);x.stroke();
}
