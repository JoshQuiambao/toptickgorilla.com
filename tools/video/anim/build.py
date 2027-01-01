"""Combine the lesson scripts, specs.py and timing.json into lessons.js, which lesson.html draws.

timing.json: for each video, its length and, per narration line, [start, length, [[word heard, second], ...]].
"text" is there when the recorded words differ from the script: captions show what is said.
When a video gets a new recording, replace its entry there, run this, then render.js.
"""
import copy,difflib,json,os,random,re,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.path.insert(0,os.path.join(HERE,'..'))
from specs import S
from setups import SETUPS
from learn import LEARN
D={};WD={}
for k,v in json.load(open(os.path.join(HERE,'timing.json'))).items():
    kind,n=k.split('-')[:2];q=SETUPS[n] if kind=='setup' else LEARN['L'+n]
    D[k]=dict(candles=q['candles'],dur=v['dur'],segments=[dict(g,start=a,dur=b,text=v['text'][i] if 'text' in v else g['text']) for i,(g,(a,b,_)) in enumerate(zip(q['segments'],v['lines']))])
    for i,l in enumerate(v['lines']):WD[(k,i)]=l[2]
norm=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
def words(k,i,s):
    dw=s['text'].split();hw=WD[(k,i)];a=[norm(w) for w in dw];b=[norm(w) for w,_ in hw];t=[None]*len(dw)
    for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        for q in range(m.size):
            if a[m.a+q]:t[m.a+q]=hw[m.b+q][1]
    hit=sum(v is not None for v in t);st,en=s['start'],s['start']+s['dur']
    if t[0] is None:t[0]=st
    pos=[0]
    for w in dw:pos.append(pos[-1]+max(2,len(w)))
    kn=[(j,v) for j,v in enumerate(t) if v is not None]+[(len(dw),en)]
    for (j,v),(j2,v2) in zip(kn,kn[1:]):
        for q in range(j+1,j2):t[q]=v+(v2-v)*(pos[q]-pos[j])/(pos[j2]-pos[j])
    for q in range(1,len(t)):t[q]=max(t[q],t[q-1]+.04)
    return dw,t,hit
def chunks(dw,t):
    out=[];c=[]
    for j,(w,x) in enumerate(zip(dw,t)):
        c.append([w,round(x,2)]);L=sum(len(a[0])+1 for a in c);rest=len(dw)-j-1
        if (w[-1] in '.?!:' and rest) or (w[-1]==',' and len(c)>=2 and rest>1) or (L>=24 and rest>1) or len(c)>=6 and rest>1:out.append(c);c=[]
    if c:out.append(c)
    return out
def chain(c):
    c=copy.deepcopy(c)
    for k,b in enumerate(c):
        if k:b[0]=c[k-1][3]
        b[1]=max(b[1],b[0],b[3]);b[2]=min(b[2],b[0],b[3])
        if b[2]>min(b[0],b[3]):b[2]=min(b[0],b[3])
    return c
def fix(c):return [[o,max(h,o,cl),min(l,o,cl),cl] for o,h,l,cl in c]
def vols(c,seed):
    r=random.Random(seed);g=[b[1]-b[2] for b in c];m=max(g);return [round(min(1,.12+.8*(x/m)**.9*(.85+.3*r.random())),3) for x in g]
hd=lambda h:(h[0][:-2],'= '+h[1],h[2]) if h[0].endswith(' =') else h
S['setup-01-ai']=S['setup-01']
S['setup-03-ai']=S['setup-03']
out={};tot=hits=0
for k,d in D.items():
    sp=S[k];segs=d['segments'];assert len(sp['h'])==len(segs),(k,len(sp['h']),len(segs))
    drop=sp.get('drop',[]);L=[];ch=[]
    for i,s in enumerate(segs):
        dw,t,h=words(k,i,s);tot+=len(dw);hits+=h
        if i==0 and dw[0]=='Setup':dw,t=dw[2:],t[2:];dw[0]=dw[0].capitalize()   # no setup numbers on screen
        ch+=chunks(dw,t)
        add=[a for a in s.get('add',[]) if a['type'] not in drop and not any(a.get(q,'').startswith(x) for q in('label','text') for x in drop if len(x)>5)]
        L.append(dict(t=round(s['start'],3),d=round(s['dur'],3),n=sp.get('shows',{}).get(i,s.get('show')),add=add,h=hd(sp['h'][i])))
    c=fix(d['candles']);o={q:v for q,v in sp.items() if q not in('h','drop','shows','sets')}
    o['sets']=[dict(sym=sp['sym'],c=c,vol=sp.get('vol') or vols(c,sum(map(ord,k))),dec=sp.get('dec',2 if c[0][0]<1000 else 0),line=sp.get('line'))]
    use=[0]*len(L);cur=0
    for i in range(len(L)):
        if i in sp.get('sets',{}):
            q=sp['sets'][i];cc=fix(q['c']);o['sets'].append(dict(sym=q['sym'],c=cc,vol=vols(cc,i),dec=q.get('dec',2 if cc[0][0]<1000 else 0),tf=q.get('tf'),line=q.get('line',sp.get('line'))));cur=len(o['sets'])-1
        elif i==sp.get('back'):cur=0
        use[i]=cur
    for i in range(len(L)):L[i]['s']=use[i]
    o.update(L=L,ch=ch,dur=d['dur'],end=round(segs[-1]['start']+segs[-1]['dur'],2));out[k]=o
print('caption words matched to the audio',hits,'/',tot)
open(os.path.join(HERE,'lessons.js'),'w').write('window.LESSONS='+json.dumps(out,separators=(',',':'),ensure_ascii=False)+';\n')
