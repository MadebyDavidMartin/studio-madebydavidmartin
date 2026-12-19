"""Read every homepage production guide and return one common plan: uploads, images, clips, wires."""
import re,html,json
from playwright.sync_api import sync_playwright
G='/home/claude/studio-madebydavidmartin/public/guides/'
TAB={'already-playing':('AP','1.2'),'colossi-2026':('COL','1.1'),'fizzypop-last-bottle':('FPLB','1.2'),'pactline-459':('DL','1.2'),'seazn-2026':('SZ','1.1'),'skylet-2026':('SKY','1.1'),'tsuzuku-2026':('TSZ','1.1')}
txt=lambda s:html.unescape(re.sub(r'<[^>]+>','',s)).strip()
class P:
    def __init__(s,slug,ver): s.slug=slug;s.ver=ver;s.up=[];s.im=[];s.cl=[];s.files={}
    def upload(s,f):
        f=f.strip(); k='file:'+f
        if f not in s.files: s.files[f]='U%d'%(len(s.up)+1); s.up.append(dict(id=s.files[f],title=f.split('/')[-1],save=f))
        return s.files[f]
    def ref(s,name):
        n=re.sub(r'^[A-Z][\w ]*: ','',name.strip()); 
        return s.files[n] if n in s.files else s.upload(n)
    def image(s,id,title,prompt,inputs,save,kind,ar='16:9'):
        assert prompt is None or len(prompt)>60,(id,prompt); s.im.append(dict(id=id,title=title,prompt=prompt,inputs=list(dict.fromkeys(inputs)),save=save,kind=kind,ar=ar)); s.files[save]=id
    def clip(s,id,title,prompt,first,last,secs,save,ar='16:9',ver=None): s.cl.append(dict(id=id,title=title,prompt=prompt,first=first,last=last,secs=secs,save=save,ar=ar))
def clean(t): return re.sub(r'\s*\((?=[^)]*\d[.:]\d)[^)]*\)','',t).strip()
def tabbed(slug):
    pre,ver=TAB[slug]; s=open(G+slug+'-production-guide.html').read(); s=s.split('<!--weave')[0]+''.join(x.split('weave-->')[-1] for x in s.split('<!--weave')[1:]); p=P(slug,ver)
    cards=re.findall(r'<section class="card" id="t\d+c\d+">.*?</section>',s,re.S)
    for c in cards:
        idm=re.search(r'class="id">([^<]+)<',c)
        if not idm or not re.fullmatch(r'[RS]\d+\w?',idm[1]): continue
        I=idm[1]; title=clean(txt(re.search(r'<h3>(.*?)</h3>',c,re.S)[1])); chips=[txt(x) for x in re.findall(r'class="chip">(.*?)</span>',c)]; chips=[x for x in chips if not x.startswith('nothing')]
        sv=txt((re.search(r'<b>Save as</b>(.*?)</span>',c,re.S) or [0,''])[1]); rd=txt((re.search(r'<b>Render</b>(.*?)</span>',c,re.S) or [0,''])[1])
        pr=[(txt(a),txt(b)) for a,b in re.findall(r'class="prh"><span>(.*?)</span>.*?<pre[^>]*>(.*?)</pre>',c,re.S)]
        if I[0]=='R':
            p.image(I,title,pr[0][1],[p.ref(x) for x in chips],sv,'ref'); continue
        secs=int(re.match(r'(\d+)',rd)[1])
        mo=[b for a,b in pr if 'otion prompt' in a]; assert len(mo)==1,(slug,I,[a for a,_ in pr]); mo=mo[0]
        st=[(a,b) for a,b in pr if re.search(r'^(Start frame|Image prompt|Step 1: start|Start frame:)',a)]
        en=[(a,b) for a,b in pr if a.startswith('End frame')]
        fn={'pactline-459':f'DL_F{I[1:]}.png'}.get(slug,f'{pre}_{I}_start.png')
        if slug=='seazn-2026': fn=f'SZ_{I}.png'
        if slug=='skylet-2026': fn=f'frames/SKY_{I}_start.png'
        s0,e0=chips,[ ]
        if slug=='already-playing' and len(chips)==4: s0,e0=chips[:2],chips[2:]
        if slug=='colossi-2026' and I=='S11': s0,e0=['COL_R1_apollo_full.png','COL_R3_city_dawn.png'],['COL_R8_city_storm.png']
        if slug=='colossi-2026' and I=='S01': p.clip(I,title,mo,p.ref('COL_R3_city_dawn.png'),None,secs,'COL_S01.mp4'); continue
        if slug=='colossi-2026' and I=='S08': e0=['COL_S07_start.png']
        if slug=='pactline-459' and I=='S3':
            p.image('S3 base',title+', room with Maya and June',pr[0][1],[p.ref(x) for x in ['DL_R4_office.png','DL_R1_maya.png','DL_R3_june.png']],'DL_F3a.png','step')
            p.image('S3 start',title,pr[1][1],[p.ref('DL_F3a.png'),p.ref('DL_R2_theo.png')],fn,'start'); st=None
        if slug=='pactline-459' and I=='S9': s0=['DL_R1_maya.png','DL_R2_theo.png','DL_F8.png']
        if st is not None:
            assert len(st)==1,(slug,I,[a for a,_ in pr]); p.image(I+' start',title,st[0][1],[p.ref(x) for x in s0],fn,'start')
        last=None
        if en:
            p.image(I+' end',title+', end frame',en[0][1],[p.ref(x) for x in e0] or [I+' start'],fn.replace('_start','_end'),'end'); last=I+' end'
        p.clip(I,title,mo,I+' start',last,secs,f'{pre}_{I}.mp4')
    return p
def scripted(pg,slug):
    p=P(slug,{'fizzypop-2026':'1.2','occupied':'1.2','solentei-first-light':'1.1','orivex-arc-7':'1.2'}[slug])
    if slug=='orivex-arc-7':
        d=pg.evaluate("({R:REFS,S:SHOTS})")
        for r in d['R']: p.image(r['id'],r['name'],r['prompt'],[],r['file'],'ref')
        for s in d['S']:
            I='S'+s['n']; p.image(I+' start',s['name'],s['image'],s['refs'],f'{I}_start.png','start')
            if s.get('endImage'): p.image(I+' end',s['name']+', end frame',s['endImage'],[I+' start'],f'{I}_end.png','end')
            p.clip(I,s['name'],s['anim'],I+' start',I+' end' if s.get('endImage') else None,8,f'{I}.mp4')
        return p
    if slug=='solentei-first-light':
        d=pg.evaluate("({R:REFS.map(r=>({...r,img:fill(r.img)})),S:SHOTS.map(r=>({...r,img:fill(r.img)})),V:VERT.map(r=>({...r,img:fill(r.img)}))})")
        nm={'SOLENTEI_369_HERO':'The car, hero view','SOLENTEI_369_REAR':'The car, rear view','DRIVER_ONE_REF':'The driver','INTERIOR_REF':'The cabin','LOC_HOUSE':'The cedar house','LOC_ROAD':'The cliff road','LOC_LOOKOUT':'The lookout'}
        F=lambda a:[p.ref(x.strip()+'.png') for x in a.split(',') if x.strip()!='nothing']
        for r in d['R']: p.image(r['id'],nm[r['name']],r['img'],F(r['attach']),r['file'],'ref')
        for s in d['S']+d['V']:
            I=s['id'];v='9:16' if I[0]=='V' else '16:9'; p.image(I+' start',s['name'],s['img'],F(s['attach']),f'AUR_{I}_start.png','start',v)
            if s.get('end'): p.image(I+' end',s['name']+', end frame',s['end'],[I+' start'],f'AUR_{I}_end.png','end')
            p.clip(I,s['name'],s['mo'],I+' start',I+' end' if s.get('end') else None,int(s['render'][0]),f'AUR_{I}.mp4',v)
        return p
    d=pg.evaluate("""['refList','shotList'].map(i=>[...document.querySelectorAll('#'+i+'>article')].map(a=>({h:a.querySelector('h3').textContent,at:([...a.querySelectorAll('p.attach')].map(x=>x.textContent)[0]||''),pr:[...a.querySelectorAll('.prompt')].map(x=>[x.querySelector('.tag').textContent,x.querySelector('pre').textContent])})))""")
    pre='FP26' if slug[0]=='f' else 'OCC'
    def at(a):
        if re.match(r'Attach: (nothing|no ref)',a): return []
        a=a.split('Do not')[0]
        if 'logo_white' in a: return [p.upload('FP26_logo_white.png'),p.upload('FP26_can_mockup.png')]
        if 'face_only' in a: return [p.upload('FP26_juno_face_only.jpg')]
        return re.findall(r'_(R\d+b?)(?![0-9])',a)
    for r in d[0]: I,t=r['h'].split(' · ',1); p.image(I,t,r['pr'][0][1],at(r['at']),f'{pre}_{I}.png','ref')
    for s in d[1]:
        if not s['pr']: continue
        I,t=s['h'].split(' · ',1); q=dict(s['pr']); k='IMAGE PROMPT' if 'IMAGE PROMPT' in q else 'KEYFRAME PROMPT'
        if 'CLOSED DOOR PLATE · IMAGE' in q:
            p.image(I+' plate start','Closed door plate',q['CLOSED DOOR PLATE · IMAGE'],[],f'{pre}_{I}_plate.png','start'); p.clip(I+' plate','Closed door plate',q['CLOSED DOOR PLATE · MOTION'],I+' plate start',None,6,f'{pre}_{I}_plate.mp4')
        p.image(I+' start',t,q[k],at(s['at']),f'{pre}_{I}_start.png','start')
        e='END FRAME' in q
        if e: p.image(I+' end',t+', end frame',q['END FRAME'],[I+' start'],f'{pre}_{I}_end.png','end')
        p.clip(I,t,q['MOTION PROMPT'],I+' start',I+' end' if e else None,6,f'{pre}_{I}.mp4')
    return p
def flamingo():
    p=P('flamingo','1.1'); N={'R1':'Frankie, full body','R2':'Frankie, face','R3':'Frankie, exact size','R4':'Marcus, portrait','R5':'Marcus, full body','R6':'The kitchen','R7':'Studio and phone'}
    for k,v in N.items():
        if k in('R2','R5'): continue   # the guide lists these as look-up references, not attached to a named shot
        p.up.append(dict(id=k,title=v,save=k))
    S=[('S01','The big bill',['R4','R6']),('S02','Frankie appears',['R3','R6']),('S03','Double take',['R4','R6']),('S04','The pitch',['R3','R6']),('S05','Unlimited',['R3','R6']),('S06','Balance act',['R3','R6']),('S07','Shoulder ride',['R3','R4','R6']),('S08b','The nest',['S06 start','R3','R4']),('S09','Packshot',['R7']),('S10','Switch to pink',['R1','R7'])]
    for i,t,a in S:
        p.image(i+' start',t,None,a,i+'_start.png','start'); p.clip(i,t,None,i+' start',None,8,i+'.mp4')
    return p
def load():
    out={}
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        for g in ['pactline-459','orivex-arc-7','solentei-first-light','flamingo','seazn-2026','occupied','colossi-2026','already-playing','fizzypop-2026','skylet-2026','tsuzuku-2026','fizzypop-last-bottle']:
            if g in TAB: out[g]=tabbed(g)
            elif g=='flamingo': out[g]=flamingo()
            else:
                pg=b.new_page(); pg.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file') else r.abort()); pg.goto('file://'+G+g+'-production-guide.html',wait_until='domcontentloaded'); out[g]=scripted(pg,g)
        b.close()
    for g,p in out.items():
        ids={x['id'] for x in p.up+p.im}
        for x in p.im: assert all(i in ids for i in x['inputs']),(g,x['id'],x['inputs'])
        for c in p.cl: assert c['first'] in ids and (not c['last'] or c['last'] in ids),(g,c)
    return out
if __name__=='__main__':
    for g,p in load().items():
        n=len(p.up)+2*len(p.im)+2*len(p.cl); e=len(p.im)+sum(len(x['inputs']) for x in p.im)+sum(2+bool(c['last']) for c in p.cl)
        print(f"{g:24} uploads {len(p.up)} refs {sum(x['kind']=='ref' for x in p.im)} frames {sum(x['kind']!='ref' for x in p.im)} clips {len(p.cl)} nodes {n} wires {e} maxrefs {max(len(x['inputs']) for x in p.im)}"); print('   uploads:',[(u['id'],u['title']) for u in p.up])
        print('   ',' ; '.join(x['id']+'<-'+'+'.join(x['inputs']) for x in p.im))
