import json,re,os,html
from plans import load,G
esc=lambda s:html.escape(str(s),quote=True)
PATH='/guides/flag-on-the-play-production-guide'
UPN={'FPLB_U1_boy.jpg':'The boy, photo','FPLB_U2_man.jpg':'The man, photo','FPLB_U3_shopkeeper.jpg':'Shopkeeper, photo','FPLB_U4_granddaughter.jpg':'Granddaughter, photo','FPLB_U5_bottle_capped.jpg':'Capped bottle, photo','FPLB_U6_store_1976_source.jpg':'1976 store, source','FPLB_U7_store_present_source.jpg':'Present store, source','FP26_logo_white.png':'Logo, white','FP26_can_mockup.png':'Can mockup','FP26_juno_face_only.jpg':'Juno, face crop','brand/SKY_LABEL_front.png':'SKYLET label art','TSZ_R4_battery (original)':'Battery, first version','TSZ_logo_v2_light.png':'TSUZUKU logo'}
NAME={'pactline-459':'4:59 for Pactline','orivex-arc-7':'ORIVEX ARC-7','solentei-first-light':'SOLENTEI First Light','flamingo':'flaminGO, Big-Carrier Bill','seazn-2026':'SEAZN, Always in Season','occupied':'OCCUPIED','colossi-2026':'COLOSSI','already-playing':'11:11 Sound Club','fizzypop-2026':'Fizzy Pop 2026','skylet-2026':'SKYLET, Feel the Lift','tsuzuku-2026':'TSUZUKU, Four Seasons','fizzypop-last-bottle':'Fizzy Pop, The Last Bottle'}
SKIN={'default':'--fa:var(--acc);--fb:#fff;--fp:var(--bg);--fi:var(--ink);--fm:var(--mute);--fl:var(--line)',
'fizzypop-2026':None,'occupied':'--fa:#D0642F;--fb:#151A1D;--fp:#1B2226;--fi:#E8E3D9;--fm:#97A3A6;--fl:#2A3338;--fh:"Cormorant Garamond","Times New Roman",serif',
'solentei-first-light':'--fa:#C9CED4;--fb:#121820;--fp:#18202A;--fi:#F2EEE6;--fm:#93A0AD;--fl:#26313D;--fh:"Marcellus","Optima",serif',
'orivex-arc-7':'--fa:var(--amber);--fb:var(--panel);--fp:var(--soft);--fi:var(--ink);--fm:var(--muted);--fl:var(--line);--fh:"Barlow Condensed","Arial Narrow",sans-serif',
'flamingo':'--fa:#B81F63;--fb:#fff;--fp:#FFF9FB;--fi:var(--plum);--fm:var(--mut);--fl:var(--line);--fh:"Fredoka",sans-serif'}
def btn(slug): return {'occupied':'#0D1012','solentei-first-light':'#0B0F14','seazn-2026':'#16181d','colossi-2026':'#16181d','orivex-arc-7':'var(--amber-ink)','skylet-2026':'#06263a'}.get(slug,'#fff')
CSS='''<style>
.fw,.fwb{font-size:15px;line-height:1.55;color:var(--fi)}.fw *,.fwb *{box-sizing:border-box}
.fwb{display:flex;flex-wrap:wrap;gap:12px 22px;align-items:center;justify-content:space-between;background:var(--fb);border:1px solid var(--fl);border-left:5px solid var(--fa);border-radius:10px;padding:14px 18px;margin:0 0 22px}
.fwb b{display:block;font-size:17px;line-height:1.3}.fwb span{color:var(--fm)}.fwb div{flex:1 1 300px;min-width:0}
.tb[data-fwt]{color:var(--ink)!important;background:var(--bg)!important;border-radius:8px 8px 0 0}
.fw .go,.fwb .go{display:inline-flex;align-items:center;min-height:44px;padding:8px 18px;border:0;border-radius:8px;background:var(--fa);color:var(--fo);font:inherit;font-weight:700;text-decoration:none;cursor:pointer;transition:filter .15s ease,transform .15s ease}.fw .go:hover,.fwb .go:hover{filter:brightness(1.1)}.fw .go:active,.fwb .go:active{transform:scale(.98)}
.fw .go.alt{background:transparent;color:var(--fi);box-shadow:inset 0 0 0 1.5px var(--fm)}
.fw :focus-visible,.fwb :focus-visible{outline:3px solid var(--fa);outline-offset:3px}
.fw{scroll-margin-top:170px}.fw h2{font-family:var(--fh,inherit);font-size:clamp(26px,4vw,36px);line-height:1.15;margin:0 0 10px;color:var(--fi);text-wrap:balance;letter-spacing:0;text-transform:none}.fw h3{font-family:var(--fh,inherit);font-size:21px;line-height:1.25;margin:34px 0 8px;color:var(--fi);letter-spacing:0;text-transform:none}
.fw p{max-width:68ch;margin:0 0 12px;color:var(--fi)}.fw .lead{font-size:17px}
.fw .fwn{display:flex;flex-wrap:wrap;gap:10px 28px;margin:18px 0 4px;padding:0;list-style:none}.fw .fwn li{margin:0;color:var(--fm)}.fw .fwn b{font-size:24px;color:var(--fi);margin-right:6px;font-variant-numeric:tabular-nums}
.fw .fwm{background:#15181C;color:#EDEFF2;border-radius:12px;margin:16px 0 0;overflow:hidden}
.fw .fwk{display:flex;flex-wrap:wrap;gap:6px 18px;padding:14px 16px;border-bottom:1px solid #2C3138;font-size:14px}.fw .fwk span{display:flex;align-items:center;gap:7px}.fw .fwk i{width:12px;height:12px;border-radius:3px;flex:none}
.fw .fws{overflow-x:auto;-webkit-overflow-scrolling:touch}.fw .fws svg{display:block}
.fw .fws text{font:600 12.5px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;fill:#15181C;pointer-events:none}.fw .fws text.t{font-weight:500;font-size:11.5px}.fw .fws text.h{fill:#AEB6C1;font-size:13px}
.fw .nd{cursor:pointer;outline:none}.fw .nd:focus-visible rect{stroke:#fff;stroke-width:3}.fw .nd,.fw .wr{transition:opacity .2s ease}.fw .wr{fill:none;stroke:#6C7683;stroke-width:1.4}.fw .pick .nd,.fw .pick .wr{opacity:.16}.fw .pick .on{opacity:1}.fw .pick .wr.on{stroke:#fff;stroke-width:2}
.fw .fwo{padding:14px 16px;border-top:1px solid #2C3138;min-height:76px;font-size:15px}.fw .fwo b{color:#fff}
.fw .fwt{overflow-x:auto;margin:10px 0 0;border:1px solid var(--fl);border-radius:10px}.fw table{width:100%;border-collapse:collapse;background:var(--fb);color:var(--fi);font-size:14px;margin:0;border:0;border-radius:0}.fw th,.fw td{padding:9px 12px;text-align:left;vertical-align:top;border:0;border-bottom:1px solid var(--fl);font-family:inherit;text-transform:none;letter-spacing:0;font-size:14px;color:var(--fi)}.fw tr:last-child td{border-bottom:0}.fw th{background:var(--fp);font-weight:700}.fw td:first-child{font-weight:600;white-space:nowrap}
.fw code{font:13px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--fp);color:var(--fi);padding:1px 5px;border-radius:4px;border:0}
.fw ol.st{margin:8px 0 0;padding-left:22px;max-width:72ch}.fw ol.st li{margin:0 0 8px}
.fw details{margin-top:14px}.fw summary{cursor:pointer;font-weight:700;padding:10px 0;min-height:44px}
.fw .fwa{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}.fw pre.ask{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--fp);color:var(--fi);border:1px solid var(--fl);border-radius:10px;padding:14px;margin:12px 0 0;font:13.5px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;max-width:none}
.fw .note0{color:var(--fm);font-size:14px;margin-top:26px;border-top:1px solid var(--fl);padding-top:14px}.fw a:not(.go){color:inherit;text-decoration:underline}
@media(prefers-reduced-motion:reduce){.fw *,.fwb *{transition:none!important}}@media print{.fwb{display:none}}
</style>'''
COL={'file':'#8DB8FF','ref':'#FFB48C','start':'#FFD27A','end':'#FFD27A','step':'#FFD27A','clip':'#C8A8FF'}
def cut(t,n): 
    if len(t)<=n: return t
    t=t[:n-1].rsplit(' ',1)[0]; return re.sub(r'[,\s]+$','',re.sub(r'\s(the|a|of|and|to|in|with|on)$','',t))+'…'
def graph(p):
    N={}
    for u in p.up: N[u['id']]=dict(id=u['id'],k='file',t=UPN.get(u['save'],u['title']),i=[],save=u['save'])
    for x in p.im: N[x['id']]=dict(id=x['id'],k=x['kind'],t=x['title'],i=x['inputs'],save=x['save'],prompt=x['prompt'],ar=x['ar'])
    for c in p.cl: N['clip '+c['id']]=dict(id='clip '+c['id'],k='clip',t=c['title'],i=[c['first']]+([c['last']] if c['last'] else []),save=c['save'],prompt=c['prompt'],secs=c['secs'],ar=c['ar'],last=c['last'])
    kids={k:[] for k in N}
    for n in N.values():
        for a in n['i']: kids[a].append(n['id'])
    def down(k,s=None):
        s=set() if s is None else s
        for c in kids[k]:
            if c not in s: s.add(c); down(c,s)
        return s
    def lev(k): return 0 if not N[k]['i'] else 1+max(lev(a) for a in N[k]['i'])
    for k,n in N.items(): n['down']=down(k); n['lev']=lev(k)
    return N
def svg(p,N):
    ref=[n for n in N.values() if n['k'] in('file','ref')]; rl=max([n['lev'] for n in ref]+[0])
    sh=[n for n in N.values() if n['k'] in('start','end','step')]
    sl={}
    def s(n):
        if n['id'] not in sl: sl[n['id']]=max([s(N[a])+1 for a in n['i'] if N[a]['k'] in('start','end','step')]+[0])
        return sl[n['id']]
    ms=max(s(n) for n in sh); W,Hh,PX,PY=158,40,206,52
    pos={}; cnt={}
    cols={n['id']:n['lev'] for n in ref}
    for n in ref: c=cols[n['id']]; pos[n['id']]=[c,cnt.get(c,0)]; cnt[c]=cnt.get(c,0)+1
    base=rl+1; rows=[c['id'] for c in p.cl]
    for n in sh: pos[n['id']]=[base+s(n),None]
    r=0; 
    for c in rows:
        mine=[n for n in sh if re.sub(r' (start|end|base)$','',n['id'])==c]; used={}
        for n in mine: 
            k=pos[n['id']][0]; pos[n['id']][1]=r+used.get(k,0); used[k]=used.get(k,0)+1
        pos['clip '+c]=[base+ms+1,r]; r+=max([1]+list(used.values()))
    H=max(r,max(cnt.values())); 
    ch=max(cnt.values())
    for n in ref: pos[n['id']][1]+= (H-cnt[pos[n['id']][0]])/2*min(1,.5)
    X=lambda k:24+pos[k][0]*PX; Y=lambda k:44+pos[k][1]*PY
    w=24*2+(base+ms+1)*PX+W; h=44+H*PY+14; o=[]
    for n in N.values():
        for a in n['i']:
            x1,y1,x2,y2=X(a)+W,Y(a)+Hh/2,X(n['id']),Y(n['id'])+Hh/2
            if n.get('last')==a and len(n['i'])>1: y2+=9
            d=max(26,min(90,abs(x2-x1)*.45)); 
            if pos[a][0]==pos[n['id']][0]: raise Exception((a,n['id']))
            o.append(f'<path class="wr" data-a="{esc(a)}" data-b="{esc(n["id"])}" d="M{x1:g} {y1:g}C{x1+d:g} {y1:g} {x2-d:g} {y2:g} {x2:g} {y2:g}"/>')
    for k,n in N.items():
        lab={'clip':k.replace('clip ','')+' clip'}.get(n['k'],k)
        full=f"{lab}: {n['t']}"
        o.append(f'<g class="nd" tabindex="0" role="button" aria-label="{esc(full)}" data-n="{esc(k)}"><title>{esc(full)}</title><rect x="{X(k):g}" y="{Y(k):g}" width="{W}" height="{Hh}" rx="7" fill="{COL[n["k"]]}"/>'+(f'<circle cx="{X(k)+W-11:g}" cy="{Y(k)+11:g}" r="4.5" fill="#1E7B46"/>' if n['k']!='file' else '')+f'<text x="{X(k)+10:g}" y="{Y(k)+16:g}">{esc(lab)}</text><text class="t" x="{X(k)+10:g}" y="{Y(k)+32:g}">{esc(cut(n["t"],24))}</text></g>')
    hd=[]
    if any(n['k']=='file' for n in ref): hd.append((0,'Uploads' if not any(n['k']=='ref' and n['lev']==0 for n in ref) else 'Uploads and references'))
    else: hd.append((0,'References'))
    if rl>=1: hd.append((1,'References built from those'))
    hd+= [(base,'Start and end frames'),(base+ms+1,'Clips')]
    for c,t in hd: o.append(f'<text class="h" x="{24+c*PX}" y="26">{t}</text>')
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="group" aria-label="Node map, left to right: references, frames, clips">'+''.join(o)+'</svg>'
def pl(n,w): return f'{n} {w}'+('' if n==1 else 's')
def join(a): return a[0] if len(a)==1 else ', '.join(a[:-1])+' and '+a[-1]
def make(p):
    g=p.slug; N=graph(p); veo=g=='orivex-arc-7'; fl=g=='flamingo'
    im=len(p.im); cl=len(p.cl); up=len(p.up); refs=[n for n in N.values() if n['k']=='ref']
    nodes=up+2*im+2*cl; wires=sum(len(n['i']) for n in N.values())+im+cl
    vm='Veo 3.1, Image to Video' if veo else f'Gemini Omni Flash {p.ver}'
    secs=sorted({c['secs'] for c in p.cl}); sc=join([str(s) for s in secs])+' seconds'
    fourk=['R3','R8'] if g=='colossi-2026' else []; vert=any(c['ar']=='9:16' for c in p.cl)
    ends=[c['id'] for c in p.cl if c['last']]
    key=max((n for n in N.values() if n['k']==('file' if fl else 'ref')),key=lambda n:len(n['down'])); lead=len(key['down'])
    cnum=lambda n:(sum(N[d]['k']!='clip' for d in n['down']),sum(N[d]['k']=='clip' for d in n['down']))
    imp=lambda n:' and '.join([pl(a,'image') for a in [cnum(n)[0]] if a]+[pl(b,'clip') for b in [cnum(n)[1]] if b]) or 'nothing else'
    # board file
    J=[];E=[]
    for n in N.values():
        if n['k']=='file': J.append(dict(id=n['id'],type='file',title=n['t'],upload=n['save'] if not fl else n['id']+' approved reference image')); continue
        c=n['k']=='clip'; pid=n['id']+' prompt'
        J.append(dict(id=pid,type='prompt',title=f"{n['id']} prompt: {n['t']}",text=n['prompt'] or '')); 
        J.append(dict(id=n['id'],type='video' if c else 'image',title=f"{n['id']}: {n['t']}",settings=dict(model=vm,duration_s=n['secs'],aspect_ratio=n['ar']) if c else dict(model='Nano Banana 2.1',resolution='4K' if n['id'] in fourk else '2K',aspect_ratio=n['ar'],thinking='High'),save_as=n['save']))
        E.append({'from':pid,'output':'prompt','to':n['id'],'input':'prompt'})
        for q,a in enumerate(n['i']): E.append({'from':a,'output':'file' if N[a]['k']=='file' else 'result','to':n['id'],'input':(['first_frame','last_frame'][q] if c else f'image_{q+1}')})
    assert len(J)==nodes and len(E)==wires; ids=[j['id'] for j in J]; assert len(set(ids))==len(ids); assert all(e['from'] in ids and e['to'] in ids for e in E); assert len({(e['to'],e['input']) for e in E})==len(E)
    L=max(n['lev'] for n in N.values()); 
    order=[[n['id'] for n in N.values() if n['lev']==l and n['k'] not in('file','clip')] for l in range(L+1)]; order=[o for o in order if o]+[[n['id'] for n in N.values() if n['k']=='clip']]
    bf=dict(project=NAME[g],purpose='Board plan for Figma Weave, mapped from the production guide. Node and input names follow the guide; match them to the node types Weave offers when building.',status='Mapped from the guide. Not yet run in Weave.',counts=dict(nodes=nodes,connections=wires),run_order=order,nodes=J,connections=E)
    if fl: bf['note']='This guide does not publish its prompts, so the prompt nodes are empty and ready to fill.'
    os.makedirs(G+'weave',exist_ok=True); json.dump(bf,open(G+f'weave/{g}-weave-board.json','w'),ensure_ascii=False,indent=1)
    # page
    sk=SKIN.get(g,SKIN['default']) or '--fa:var(--acc2,#C8102E);--fb:transparent;--fp:transparent;--fi:inherit;--fm:inherit;--fl:currentColor'
    if g=='fizzypop-2026': sk=FZ
    sk+=f';--fo:{btn(g)}'
    goto='href="#figma-weave"'
    ban=f'''<div class="fwb" style='{sk}'><div><b>This film is also a repeatable workflow</b><span>Every step is mapped as a node for Figma Weave, so a team can swap one part and rerun only what changes. {nodes} nodes, {wires} connections.</span></div><a class="go" {goto} data-fw>See the workflow</a></div>'''
    rows=''
    if up: rows+=f'<tr><td>File</td><td>{up}</td><td>One image per node</td><td><code>file</code> goes to <code>image_1</code>, <code>image_2</code> and so on</td></tr>'
    rows+=f'<tr><td>Prompt</td><td>{im+cl}</td><td>{"The full prompt text for that step" if fl else "The full prompt text from this guide, pasted whole"}</td><td><code>prompt</code> goes to the <code>prompt</code> input of its image or video node</td></tr>'
    rows+=f'<tr><td>Image</td><td>{im}</td><td>Nano Banana 2.1, 2K{" ("+join(fourk)+" at 4K)" if fourk else ""}, 16:9{" (vertical frames 9:16)" if vert else ""}, thinking High</td><td><code>result</code> goes to the next image, or to a clip as its first{" or last" if ends else ""} frame</td></tr>'
    rows+=f'<tr><td>Video</td><td>{cl}</td><td>{vm}, {sc}, 16:9{" (vertical clips 9:16)" if vert else ""}</td><td>Takes a <code>prompt</code> and a first frame'+(f'. {join(ends)} also {"take" if len(ends)>1 else "takes"} a last frame' if ends else '')+'</td></tr>'
    st=[]
    if up: st.append(f'<b>Add the {pl(up,"source image")}.</b> Put one image in each File node.')
    wv=[o for o in order[:-1]]
    rf=[[i for i in o if N[i]['k']=='ref'] for o in wv]; rf=[o for o in rf if o]
    if rf: st.append(f'<b>Run the references.</b> Start with {join(rf[0])}'+(''.join(f', then {join(o)}' for o in rf[1:]))+('. Approve each group before running the next.' if len(rf)>1 else '. Approve them all before you make a frame.'))
    ds=[n for n in N.values() if n['k'] in('start','step','end') and any(N[a]['k'] in('start','step','end') for a in n['i'])]
    st.append(f'<b>Run the {pl(im-len(refs),"frame")}.</b> Check each one against the references before you animate it.'+(f' {join([n["id"] for n in ds])} {"build" if len(ds)>1 else "builds"} on an earlier frame, so {"they wait" if len(ds)>1 else "it waits"} for that one.' if ds else ''))
    st.append(f'<b>Run the {pl(cl,"clip")}.</b> Each takes its approved frame and its motion prompt.')
    st.append('<b>Finish outside the board.</b> Voice, music, graphics, sound and the edit follow the rest of this guide.')
    top=sorted([n for n in N.values() if n['k'] in('ref','file') and n['down']],key=lambda n:-len(n['down']))
    sw=''.join(f'<tr><td>{esc(n["id"])}</td><td>{esc(n["t"])}</td><td>{imp(n)}</td></tr>' for n in top)
    wt=''.join(f'<tr><td>{esc(k.replace("clip ","")+" clip" if n["k"]=="clip" else k)}</td><td>{esc(n["t"])}</td><td>'+(', '.join((f'first frame: {a}' if q==0 else f'last frame: {a}') if n['k']=='clip' else f'<code>image_{q+1}</code>: {a}' for q,a in enumerate(n['i'])) or 'prompt only')+f'</td><td>{(str(n["secs"])+" s") if n["k"]=="clip" else ("4K" if k in fourk else "2K")}</td></tr>' for k,n in N.items() if n['k']!='file')
    ask=f'Build this as a board in Figma Weave, using the attached board file ({g}-weave-board.json). First check which node types and settings my Weave workspace offers, and tell me about any that don\'t match the file. Then create the nodes in run order, paste every prompt in full, and connect them exactly as the file lists. Group the board into references, frames and clips. Don\'t run anything. When it is built, count the nodes and connections and compare them with the file.'
    D={k:dict(l=(k.replace('clip ','')+' clip' if n['k']=='clip' else k),t=n['t'],d=sorted(n['down']),u=[],m=imp(n)) for k,n in N.items()}
    extra=' This guide doesn\'t publish its prompts, so the file\'s prompt nodes are empty and ready to fill.' if fl else ''
    veon=' Veo and its last-frame input need checking in your workspace before S03 is built.' if veo else ''
    flp='<p><b>What is missing here:</b> this guide explains how the film was made but doesn\'t publish the prompts. The workflow below shows every step, setting and connection, and you would add your own prompts.</p>' if fl else ''
    flr=' The guide also lists R2 and R5, which are look-up references and are not attached to a named shot, so they are left off the board.' if fl else ''
    lo='your own character, product or place' 
    sec=f'''<section class="fw" id="figma-weave" style='{sk}' aria-labelledby="fwh"><h2 id="fwh">The repeatable workflow, for Figma Weave</h2>
<p class="lead">This guide produced one finished film. Here the same process is mapped as a node-based workflow: every prompt, image and clip is a node, wired in the order it runs. Someone else on a team can open it, swap a character, product or place, and make the next version without starting again.</p>{flp}
<ul class="fwn"><li><b>{nodes}</b>nodes</li><li><b>{wires}</b>connections</li><li><b>{im}</b>images</li><li><b>{cl}</b>{"clip" if cl==1 else "clips"}</li></ul>
<h3>The board</h3><p>Select any node to see what feeds it and what has to run again if it changes.</p>
<div class="fwm"><div class="fwk">{'<span><i style="background:#8DB8FF"></i>Upload</span>' if up else ''}{'<span><i style="background:#FFB48C"></i>Reference</span>' if refs else ''}<span><i style="background:#FFD27A"></i>Start or end frame</span><span><i style="background:#C8A8FF"></i>Clip</span><span><i style="background:#1E7B46;border-radius:50%"></i>Has its own prompt node</span></div><div class="fws" tabindex="0" role="region" aria-label="Node map, scrolls sideways">{svg(p,N)}</div><div class="fwo" aria-live="polite"><b>{esc(key["id"])}, {esc(key["t"])}</b> has the widest reach. Change it and {imp(key)} run again.</div></div>
<h3>Node settings</h3><div class="fwt"><table><tr><th>Node</th><th>How many</th><th>Set it to</th><th>How it connects</th></tr>{rows}</table></div>
<h3>Run order</h3><ol class="st">{''.join(f"<li>{s}</li>" for s in st)}</ol>
<h3>Make the next version</h3><p>Swap one input for {lo}, and only the steps that depend on it run again. Everything else stays as approved.</p><div class="fwt"><table><tr><th>Swap</th><th>What it is</th><th>What runs again</th></tr>{sw}</table></div>
<details><summary>Every node and what connects to it</summary><div class="fwt"><table><tr><th>Node</th><th>Title</th><th>Inputs</th><th>Setting</th></tr>{wt}</table></div></details>
<h3>Hand it to Claude</h3><p>The board file lists every node, {"setting" if fl else "prompt, setting"} and connection. With Figma connected to Claude, attach the file and send the request below.{extra}</p>
<div class="fwa"><a class="go" href="/guides/weave/{g}-weave-board.json" download>Download the board file</a><button class="go alt" type="button" data-fwc>Copy the request</button></div><pre class="ask">{esc(ask)}</pre>
<p class="note0">This board is mapped from the guide and hasn't been run in Weave yet; the film itself was made outside Weave. The method is proven on an earlier board: <a href="{PATH}">Flag on the Play</a>, 34 nodes, ran all its references and start frames in Weave. Image nodes use Nano Banana 2.1 because Nano Banana Pro wasn't offered in Weave when I built that board, so frames can differ slightly. Video nodes need a paid Weave plan.{veon}{flr}</p>
</section>'''
    js='''<script>(()=>{const D=%s,r=document.getElementById('figma-weave'),s=r.querySelector('svg'),o=r.querySelector('.fwo'),o0=o.innerHTML;let cur='';
const up=k=>{const z=new Set();(function f(x){s.querySelectorAll('.wr').forEach(w=>{if(w.dataset.b===x&&!z.has(w.dataset.a)){z.add(w.dataset.a);f(w.dataset.a)}})})(k);return z};
function pick(k){if(cur===k||!k){cur='';s.classList.remove('pick');o.innerHTML=o0;return}cur=k;const d=D[k],dn=new Set(d.d),u=up(k),on=x=>x===k||dn.has(x)||u.has(x);s.classList.add('pick');s.querySelectorAll('.nd').forEach(n=>n.classList.toggle('on',on(n.dataset.n)));s.querySelectorAll('.wr').forEach(w=>{const a=w.dataset.a,b=w.dataset.b;w.classList.toggle('on',(u.has(a)&&(u.has(b)||b===k))||((a===k||dn.has(a))&&dn.has(b)))});
o.textContent='';const b=document.createElement('b');b.textContent=d.l+', '+d.t;o.append(b,u.size?' is built from '+[...u].map(x=>D[x].l).sort().join(', ')+'.':' is a starting point.',d.d.length?' Change it and '+d.m+' run again.':' Rerun it on its own; nothing else changes.')}
s.addEventListener('click',e=>{const n=e.target.closest('.nd');pick(n&&n.dataset.n)});s.addEventListener('keydown',e=>{const n=e.target.closest('.nd');if(n&&(e.key==='Enter'||e.key===' ')){e.preventDefault();pick(n.dataset.n)}if(e.key==='Escape')pick('')});
r.querySelector('[data-fwc]').addEventListener('click',async e=>{const b=e.currentTarget,p=r.querySelector('.ask');try{await navigator.clipboard.writeText(p.textContent);b.textContent='Copied'}catch(_){const g=document.createRange();g.selectNodeContents(p);const q=getSelection();q.removeAllRanges();q.addRange(g);b.textContent='Selected, now copy'}setTimeout(()=>b.textContent='Copy the request',1600)});
const tab=document.querySelector('.tb[data-fwt]');function open(){if(tab)tab.click();const h=document.querySelector('header');r.style.scrollMarginTop=(h&&getComputedStyle(h).position==='sticky'?h.offsetHeight+22:24)+'px';r.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
document.querySelectorAll('[data-fw]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();history.replaceState(null,'','#figma-weave');open()}));if(location.hash==='#figma-weave')setTimeout(open,60)})()</script>'''%json.dumps(D,ensure_ascii=False).replace('</','<\\/')
    return ban,sec,js,nodes,wires
def m(s): return '<!--weave-->'+s+'<!--/weave-->'
def strip(s): return re.sub(r'<!--weave-->.*?<!--/weave-->','',s,flags=re.S)
def sub1(s,a,b):
    assert s.count(a)==1,(a,s.count(a)); return s.replace(a,b)
FZ=''
def inject(p):
    f=G+p.slug+'-production-guide.html'; s=strip(open(f).read()); ban,sec,js,n,w=make(p); g=p.slug
    lnk='<a href="#figma-weave" data-fw><b>Figma Weave workflow</b></a>'
    h='' 
    if '<title>' in s and s.find('</head>')>0: s=sub1(s,'</head>',m(CSS)+'</head>')
    else: s=s.replace('<style>',m(CSS)+'<style>',1)
    if '.tb{' in s:
        k=len(re.findall(r'<button class="tb"',s)); s=sub1(s,'</nav></header>',m(f'<button class="tb" data-t="{k}" data-fwt>Figma Weave workflow</button>')+'</nav></header>')
        s=s.replace('<main>','<main>'+m(ban),1); s=sub1(s,'</main>',m(f'<div class="pane" id="pane{k}">{sec}</div>')+'</main>'); i=s.rfind('</body>'); s=s[:i]+m(js)+s[i:]
        assert len(re.findall(r'class="pane"',s))==k+1
    elif g=='flamingo':
        s=s.replace('<main class="wrap">','<main class="wrap">'+m('<div style="height:26px"></div>'+ban),1); s=sub1(s,'</main>',m(sec)+'</main>'); i=s.rfind('</body>'); s=s[:i]+m(js)+s[i:]
    elif g=='orivex-arc-7':
        i=s.find('</header>')+9; s=s[:i]+m(ban)+s[i:]; i=s.rfind('<script>'); s=s[:i]+m(f'<div class="wrap" style="padding-top:0">{sec}</div>')+s[i:]; i=s.rfind('</body>'); s=s[:i]+m(js)+s[i:]
    else:
        s=re.sub(r'(<nav aria-label="Sections">.*?)(\n?</nav>|<div class="prog" id="prog">0 of 0 done</div>\n</nav>)',lambda q:q[1]+m(lnk)+q[2],s,count=1,flags=re.S)
        s=s.replace('</header>','</header>'+m(ban),1); s=sub1(s,'</main>',m(sec)+'</main>'); i=s.rfind('</body>'); i=i if i>0 else len(s); s=s[:i]+m(js)+s[i:]
    open(f,'w').write(s); print(f'{g:24} {n:4} nodes {w:4} wires')
if __name__=='__main__':
    P=load(); s=open(G+'fizzypop-2026-production-guide.html').read(); v=dict(re.findall(r'(--[\w-]+)\s*:\s*([^;}]+)',re.search(r':root\s*\{(.*?)\}',s,re.S)[1])); print(v)
    FZ='--fa:#C40E25;--fb:var(--card);--fp:var(--code);--fi:var(--fg);--fm:var(--muted);--fl:var(--line);--fh:var(--display)'
    for p in P.values(): inject(p)
