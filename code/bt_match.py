import json,unicodedata,collections,datetime as dt,statistics as st
def nm(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').lower().replace('.','').replace("'",'').strip()
R=json.load(open('raw22s.json'));G=json.load(open('graded_v17.json'))['rows']
def stat(r,s):
    P,Rb,A=r[17],r[11],r[12]
    return {'Points':P,'Rebounds':Rb,'Assists':A,'Pts+Rebs+Asts':P+Rb+A,'Pts+Rebs':P+Rb,'Pts+Asts':P+A,'Rebs+Asts':Rb+A,'3-PT Made':r[7],'3-PT Attempted':r[8],'FG Made':r[5],'FG Attempted':r[6],'Free Throws Made':r[9],'Free Throws Attempted':r[10],'Two Pointers Made':r[5]-r[7],'Two Pointers Attempted':r[6]-r[8],'Steals':r[13],'Blocked Shots':r[14],'Blks+Stls':r[13]+r[14],'Turnovers':r[15],'Personal Fouls':r[16],'Fantasy Score':round(P+1.2*Rb+1.5*A+3*r[13]+3*r[14]-r[15],1),'Offensive Rebounds':r[18],'Defensive Rebounds':Rb-r[18]}.get(s)
FIX={'SA':'SAS','NY':'NYK','GS':'GSW','NO':'NOP','WSH':'WAS','UTAH':'UTA'}
log=collections.defaultdict(list) # name -> [(dt,date,opp,row)]
for g in R['g']:
    teams={FIX.get(r[2],r[2]) for r in g[3]}
    d=g[1]
    for r in g[3]:
        t=FIX.get(r[2],r[2]);opp=[x for x in teams if x!=t]
        log[nm(r[1])].append((d,opp[0] if len(opp)==1 else None,r))
for k in log: log[k].sort(key=lambda x:x[0])
def cdate(d): return (dt.datetime.strptime(d,'%Y-%m-%dT%H:%MZ')-dt.timedelta(hours=6)).date().isoformat()
rows=[]
for x in G:
    date,pl,s,line,side,conf,prob,act,res,tag=x[:10];proj=x[12] if len(x)>12 else None
    if tag not in('v11','v11nr') or proj is None or s=='Dunks' or res not in('HIT','MISS'):continue
    L=log.get(nm(pl))
    if not L:continue
    cur=[e for e in L if cdate(e[0])==date]
    if not cur:continue
    d0,opp,_=cur[0]
    prior=[e for e in L if e[0]<d0 and e[2][4]>0]
    vs=[e for e in prior if e[1]==opp]
    if len(prior)<10:continue
    sv=[stat(e[2],s) for e in prior];sa=sum(sv)/len(sv)
    n=len(vs)
    if n:
        vv=[stat(e[2],s) for e in vs];oa=sum(vv)/n
    else: vv=[];oa=sa
    rows.append(dict(date=date,pl=pl,s=s,line=line,side=side,conf=conf,hit=res=='HIT',proj=proj,sa=sa,oa=oa,n=n,vv=vv))
print(len(rows),'rows with history; with n>=1:',sum(r['n']>=1 for r in rows),'n>=2:',sum(r['n']>=2 for r in rows))
json.dump(rows,open('bt_rows.json','w'))
def adj(r,w=0.5,cap=0.10,k=4):
    if r['n']==0:return r['proj']
    a=w*(r['oa']-r['sa'])*r['n']/(r['n']+k);m=cap*abs(r['proj']);a=max(-m,min(m,a));return r['proj']+a
def edge(r,p): return (p-r['line'])*(1 if r['side']=='More' else -1)/max(r['line'],0.5)
def rep(name,sub):
    if sub: print(f'{name}: {sum(r["hit"] for r in sub)}/{len(sub)} {100*sum(r["hit"] for r in sub)/len(sub):.1f}%')
base=rows
rep('all',base)
# all-games-wrong
def wrong(r):
    if r['n']<2:return False
    return all((v<=r['line']) if r['side']=='More' else (v>=r['line']) for v in r['vv'])
def right(r):
    if r['n']<2:return False
    return all((v>r['line']) if r['side']=='More' else (v<r['line']) for v in r['vv'])
rep('all vs-opp games went wrong way (n>=2)',[r for r in rows if wrong(r)])
rep('all vs-opp games went right way (n>=2)',[r for r in rows if right(r)])
rep('mixed n>=2',[r for r in rows if r['n']>=2 and not wrong(r) and not right(r)])
rep('n<2',[r for r in rows if r['n']<2])
for hi in ('High','Medium'):
    rep(hi+' all',[r for r in rows if r['conf']==hi])
    rep(hi+' wrong',[r for r in rows if r['conf']==hi and wrong(r)])
    rep(hi+' right/mixed',[r for r in rows if r['conf']==hi and not wrong(r)])
# top-K by edge old vs new, per day
for K in (10,15,30):
  for lab,f in (('old',lambda r:edge(r,r['proj'])),('new',lambda r:edge(r,adj(r)))):
    sel=[]
    for d in sorted({r['date'] for r in rows}):
        day=sorted([r for r in rows if r['date']==d],key=lambda r:-f(r))[:K];sel+=day
    rep(f'top{K}/day {lab}',sel)
# pick agreement
for w in (0.25,0.5,1.0):
    agree=[r for r in rows if r['n']>=2 and edge(r,adj(r,w))>0]; flip=[r for r in rows if r['n']>=2 and edge(r,adj(r,w))<=0]
    rep(f'w={w} n>=2 still favors',agree);rep(f'w={w} n>=2 flipped',flip)
