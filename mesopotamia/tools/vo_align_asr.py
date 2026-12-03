# Раскладка озвучки по фразам через распознавание речи (faster-whisper, слова с таймкодами).
# Посимвольное выравнивание текста сценария с распознанным текстом; цифры ASR переводятся в слова (num2words).
# Запуск: python3 vo_align_asr.py script_ru.md <папка asr: ruNN.json> <папка озвучки: voNN.mp3> timing_ru.json
# Выход: как timing.json (rows: i,start,end,snap,text) + words (слова сценария с таймкодами) + sim (сходство с распознанным).
import re,json,sys,subprocess,difflib
from num2words import num2words
script,asr,vod,outp=sys.argv[1:5]
t=open(script).read()
chap={}
for s in re.split(r'^### ',t,flags=re.M)[1:]:
    title,body=s.split('\n',1)
    m=re.match(r'(\d+)\.',title); key=int(m.group(1)) if m else 'outro'
    chap[key]=re.sub(r'\[[^\]]+\]\s*','',body).strip()
chap[12]=chap[12]+'\n\n'+chap.pop('outro')
def sentences(text):
    out=[]
    for para in text.split('\n\n'):
        out+=[p for p in re.split(r'(?<=[.!?…»])\s+(?=[А-ЯЁA-Z0-9«"—])',para.strip()) if p]
    return out
def norm(s): return s.lower().replace('́','').replace('ё','е')
def asr_words(W):
    out=[]
    for w in W:
        x=norm(w['w']).strip()
        x=re.sub(r'(\d)[ ,](?=\d{3})',r'\1',x)
        x=re.sub(r'\d+',lambda m: ' '+num2words(int(m.group()),lang='ru')+' ',x)
        out.append((re.sub(r'[^а-яa-z]','',x),w['s'],w['e']))
    return out
res={}
for k in range(13):
    f=f'{vod}/vo{k:02d}.mp3'
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    pz=json.load(open(f+'.json'))['pauses']
    A=asr_words(json.load(open(f'{asr}/ru{k:02d}.json')))
    a_chars=''.join(w for w,_,_ in A); a_word=[i for i,(w,_,_) in enumerate(A) for _ in w]
    S=sentences(chap[k])
    s_chars=''; s_sent=[]
    for i,s in enumerate(S):
        c=re.sub(r'[^а-яa-z]','',norm(s)); s_chars+=c; s_sent+=[i]*len(c)
    sm=difflib.SequenceMatcher(None,s_chars,a_chars,autojunk=False)
    m={}
    for b in sm.get_matching_blocks():
        for q in range(b.size): m[b.a+q]=b.b+q
    rows=[]; pos=0
    for i,s in enumerate(S):
        n=sum(1 for x in s_sent if x==i); idx=[m[p] for p in range(pos,pos+n) if p in m]
        if idx:
            w0,w1=a_word[idx[0]],a_word[idx[-1]]
            st,en=A[w0][1],A[w1][2]
            hyp=''.join(A[j][0] for j in range(w0,w1+1))
            sim=difflib.SequenceMatcher(None,s_chars[pos:pos+n],hyp,autojunk=False).ratio()
        else: st=en=None; sim=0
        rows.append({'i':i+1,'start':st,'end':en,'text':s,'sim':round(sim,2)}); pos+=n
    # дыры (не найдено) — интерполяция между соседями
    for j,r in enumerate(rows):
        if r['start'] is None:
            r['start']=rows[j-1]['end'] if j else 0.0
            nxt=next((x['start'] for x in rows[j+1:] if x['start'] is not None),dur)
            r['end']=nxt
    # монотонность и snap к паузам
    for j in range(1,len(rows)):
        if rows[j]['start']<rows[j-1]['end']: rows[j]['start']=rows[j-1]['end']
    for r in rows:
        r['snap']=any(abs(r['end']-a)<0.3 for a,b in pz)
        r['start']=round(r['start'],2); r['end']=round(r['end'],2)
    lead=pz[0][1] if pz and pz[0][0]<0.05 else 0.0
    tail=(dur-pz[-1][0]) if pz and abs(pz[-1][1]-dur)<0.06 else 0.0
    res[k]={'dur':round(dur,3),'lead':round(lead,2),'tail':round(tail,2),'words':len(chap[k].split()),'rows':rows,
            'asr':[[w,s,e] for w,s,e in A]}
    low=[(r['i'],r['sim']) for r in rows if r['sim']<0.8]
    print(k,round(dur,1),'rows',len(rows),'low',low)
json.dump(res,open(outp,'w'),indent=1,ensure_ascii=False)
