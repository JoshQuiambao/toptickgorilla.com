// node render.js outDir audioDir id [id...]: draws each lesson frame by frame and adds its narration.
// audioDir holds <id>.mp4 or <id>.wav (the narration the timings in lessons.js belong to). Also writes the thumbnail.
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),path=require('path');
const [out,aud,...ids]=process.argv.slice(2),F=30;
(async()=>{const b=await chromium.launch();
const one=async k=>{const p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>{console.log('ERR',k,e.message);process.exitCode=1});
 await p.goto('file://'+path.join(__dirname,'lesson.html')+'#'+k);await p.evaluate(()=>ready);const T=Math.floor(await p.evaluate(()=>DUR)*F);
 const a=[path.join(aud,k+'.wav'),path.join(aud,k+'.mp4')].find(f=>fs.existsSync(f)),o=path.join(out,k+'.mp4');
 const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',''+F,'-i','-','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','21','-pix_fmt','yuv420p','-vf','scale=1280:720:flags=lanczos:out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','2',...(a.endsWith('.wav')?['-c:a','aac','-b:a','160k']:['-c:a','copy']),'-shortest','-movflags','+faststart',o],{stdio:['pipe','inherit','inherit']});
 for(let f=0;f<T;f++){const u=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',.95)},f/F);if(!ff.stdin.write(Buffer.from(u.slice(23),'base64')))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();const c=await new Promise(r=>ff.on('close',r));if(c)throw new Error(k+' ffmpeg '+c);
 const s=await p.evaluate(()=>{const l=L[L.length-1];return l.t+l.d*.8});execFileSync('ffmpeg',['-v','error','-y','-ss',''+s,'-i',o,'-frames:v','1','-vf','scale=640:-1:flags=lanczos,crop=640:285:0:0','-q:v','3',path.join(out,k+'.jpg')]);
 await p.close();console.log('done',k,(T/F).toFixed(1)+'s')};
let i=0;await Promise.all([0,1,2,3].map(async()=>{while(i<ids.length)await one(ids[i++])}));await b.close()})();
