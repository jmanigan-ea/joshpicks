import json,collections,unicodedata,subprocess,sys,os,datetime
os.chdir('/home/claude/pp8')
PAY=sys.argv[1]; ASOF=sys.argv[2]; PULLED=sys.argv[3]
FIX={'SA':'SAS','NY':'NYK','GS':'GSW','NO':'NOP','WSH':'WAS','UTAH':'UTA'};fx=lambda a:FIX.get(a,a)
def nm(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').lower().replace('.','').replace("'",'').replace('’','').strip()
P=json.load(open(PAY));out=P['out']
GM=json.load(open('gm30b.json'))
tipof={}
for g in GM:
    tipof[fx(g['home'])]=g['tipUTC'];tipof[fx(g['away'])]=g['tipUTC']
# box text order is stl|blk|to|pf; scorer expects blk|stl|pf|to. Swap on ingest (bug fixed Dec 22: Turnovers/PF and Steals/Blocks were swapped for Dec 16+ games)
def swp(r):
    r[13],r[14]=r[14],r[13];r[15],r[16]=r[16],r[15];return r
R=json.load(open('/home/claude/pp6/raw17s.json'))
# ---- add Dec 17 games
cur=None;games=[]
for ln in open('box17.txt'):
    ln=ln.rstrip('\n')
    if ln.startswith('#'):
        eid,dt=ln[1:].split('|');cur=[eid,dt,[],[]];games.append(cur);continue
    if ln.startswith('DUNKS|'):continue
    f=ln.split('|');row=[f[0],f[1],f[2],int(f[3])]+list(map(int,f[4:]))
    cur[3].append(swp(row))
for g in games:
    g[2]=sorted({r[2] for r in g[3]});R['g'].append(g)
# ---- Dec 16 slate: player rows were missing (team totals only). Merge them in.
B16={};cur=None;D16={}
for ln in open('box16.txt'):
    ln=ln.rstrip('\n')
    if ln.startswith('#'):cur=ln[1:].split('|')[0];B16[cur]=[];continue
    if ln.startswith('DUNKS|'):
        for k,v in json.loads(ln[6:]).items():D16[k+'|'+cur]=v
        continue
    f=ln.split('|');B16[cur].append(swp([f[0],f[1],f[2],int(f[3])]+list(map(int,f[4:]))))
nfix=0
for g in R['g']:
    if g[0] in B16:
        have_t={r[2] for r in g[3] if not str(r[0]).startswith('T_')}
        add=[r for r in B16[g[0]] if r[2] not in have_t]
        if add:g[3]=list(g[3])+add;nfix+=1
print('dec16 games repaired',nfix)
assert nfix==13
# remove team-total stub rows (T_*) in repaired games: player rows now supply the totals
for g in R['g']:
    if any(str(r[0]).startswith('T_') for r in g[3]) and g[0] in B16:
        g[3]=[r for r in g[3] if not str(r[0]).startswith('T_')]
have={x[0] for x in R['g'][:-3]}
assert all(g[0] not in have for g in games)
# ---- Dec 18 games
g18=[];cur=None;D18={}
for ln in open('box18.txt'):
    ln=ln.rstrip('\n')
    if ln.startswith('#'):
        eid,dt=ln[1:].split('|');cur=[eid,dt,[],[]];g18.append(cur);continue
    if ln.startswith('DUNKS|'):
        for k,v in json.loads(ln[6:]).items():D18[k+'|'+cur[0]]=v
        continue
    f=ln.split('|');cur[3].append(swp([f[0],f[1],f[2],int(f[3])]+list(map(int,f[4:]))))
for g in g18:
    g[2]=sorted({r[2] for r in g[3]})
assert len(g18)==12 and not any(g[0] in {x[0] for x in R['g']} for g in g18)
R['g']+=g18
g19=[];cur=None;D19={}
for ln in open('box19.txt'):
    ln=ln.rstrip('\n')
    if ln.startswith('#'):
        eid,dt=ln[1:].split('|');cur=[eid,dt,[],[]];g19.append(cur);continue
    if ln.startswith('DUNKS|'):
        for k,v in json.loads(ln[6:]).items():D19[k+'|'+cur[0]]=v
        continue
    f=ln.split('|');cur[3].append(swp([f[0],f[1],f[2],int(f[3])]+list(map(int,f[4:]))))
for g in g19:
    g[2]=sorted({r[2] for r in g[3]})
assert len(g19)==4 and not any(g[0] in {x[0] for x in R['g']} for g in g19)
R['g']+=g19
g20=[];cur=None;D20={}
for ln in open('box20.txt'):
    ln=ln.rstrip('\n')
    if ln.startswith('#'):
        eid,dt=ln[1:].split('|');cur=[eid,dt,[],[]];g20.append(cur);continue
    if ln.startswith('DUNKS|'):
        for k,v in json.loads(ln[6:]).items():D20[k+'|'+cur[0]]=v
        continue
    f=ln.split('|');cur[3].append(swp([f[0],f[1],f[2],int(f[3])]+list(map(int,f[4:]))))
for g in g20:
    for r in g[3]:r[2]=FIX.get(r[2],r[2])
    g[2]=sorted({r[2] for r in g[3]})
assert len(g20)==10 and not any(g[0] in {x[0] for x in R['g']} for g in g20)
R['g']+=g20
g21=[];cur=None;D21={}
for ln in open('box21.txt'):
    ln=ln.rstrip('\n')
    if ln.startswith('#'):
        eid,dt=ln[1:].split('|')[:2];cur=[eid,dt,[],[]];g21.append(cur);continue
    if ln.startswith('DUNKS|'):
        for k,v in json.loads(ln[6:]).items():D21[k+'|'+cur[0]]=v
        continue
    f=ln.split('|');cur[3].append(swp([f[0],f[1],f[2],int(f[3])]+list(map(int,f[4:]))))
for g in g21:
    for r in g[3]:r[2]=FIX.get(r[2],r[2])
    g[2]=sorted({r[2] for r in g[3]})
assert len(g21)==10 and not any(g[0] in {x[0] for x in R['g']} for g in g21)
R['g']+=g21
g22=[];cur=None;D22={}
for ln in open('box22.txt'):
    ln=ln.rstrip('\n')
    if ln.startswith('#'):
        eid,dt=ln[1:].split('|')[:2];cur=[eid,dt,[],[]];g22.append(cur);continue
    if ln.startswith('DUNKS|'):
        for k,v in json.loads(ln[6:]).items():D22[k+'|'+cur[0]]=v
        continue
    f=ln.split('|');cur[3].append(swp([f[0],f[1],f[2],int(f[3])]+list(map(int,f[4:]))))
for g in g22:
    for r in g[3]:r[2]=FIX.get(r[2],r[2])
    g[2]=sorted({r[2] for r in g[3]})
assert len(g22)==3 and not any(g[0] in {x[0] for x in R['g']} for g in g22)
R['g']+=g22
g23=[];cur=None;D23={}
for ln in open('box23.txt'):
    ln=ln.rstrip('\n')
    if ln.startswith('#'):
        eid,dt=ln[1:].split('|')[:2];cur=[eid,dt,[],[]];g23.append(cur);continue
    if ln.startswith('DUNKS|'):
        for k,v in json.loads(ln[6:]).items():D23[k+'|'+cur[0]]=v
        continue
    f=ln.split('|');cur[3].append(swp([f[0],f[1],f[2],int(f[3])]+list(map(int,f[4:]))))
for g in g23:
    for r in g[3]:r[2]=FIX.get(r[2],r[2])
    g[2]=sorted({r[2] for r in g[3]})
assert len(g23)==15 and not any(g[0] in {x[0] for x in R['g']} for g in g23)
R['g']+=g23
g25=[];cur=None;D25={}
for ln in open('box25.txt'):
    ln=ln.rstrip('\n')
    if not ln.strip():continue
    if ln.startswith('#'):
        eid,dt=ln[1:].split('|')[:2];cur=[eid,dt,[],[]];g25.append(cur);continue
    if ln.startswith('DUNKS|'):
        for k,v in json.loads(ln[6:]).items():D25[k+'|'+cur[0]]=v
        continue
    f=ln.split('|');cur[3].append(swp([f[0],f[1],f[2],int(f[3])]+list(map(int,f[4:]))))
for g in g25:
    for r in g[3]:r[2]=FIX.get(r[2],r[2])
    g[2]=sorted({r[2] for r in g[3]})
assert len(g25)==38 and not any(g[0] in {x[0] for x in R['g']} for g in g25)
R['g']+=g25
# Dec 17 dunks from box17
D17={};cur=None
for ln in open('box17.txt'):
    ln=ln.rstrip('\n')
    if ln.startswith('#'):cur=ln[1:].split('|')[0];continue
    if ln.startswith('DUNKS|'):
        for k,v in json.loads(ln[6:]).items():D17[k+'|'+cur]=v
# ---- rosters, injuries, hist, dunks
tn={fx(t) for g in GM for t in (g['home'],g['away'])}
lat={}
for eid,dt,teams,rows in sorted(R['g'],key=lambda g:g[1]):
    for r in rows:
        if not str(r[0]).startswith('T_'):lat[r[0]]=(r[1],r[2])
old={a[0]:a for a in R['ro']}
ro2=[[i,n,t] for i,(n,t) in lat.items()]
ro2+=[a for i,a in old.items() if i not in lat]
NF={'3064482':'Bobby Portis Jr.','5060701':'Christian Anderson Jr.'}
ro2=[[a[0],NF.get(a[0],a[1]),a[2]] for a in ro2]
TF={'Anthony Davis':'GSW','Draymond Green':'WAS','Kristaps Porzingis':'WAS','Moses Moody':'WAS'}  # trade: ESPN current teams
ro2=[[a[0],a[1],TF.get(a[1],a[2])] for a in ro2]
R['ro']=ro2
print('ro built',len(ro2))
R['inj']=P['inj']
R['hist']=dict(P['hist']);
# players with no history vs tonight's opp keep nothing (stale entries removed)
for n in list(R['hist']):
    if n not in P['hist']:pass
D=dict(json.load(open('pay18.json'))['dunks'])
for k,v in P['dunks']:D[k]=v
for dd in (D16,D17,D18,D19,D20,D21,D22,D23,D25):
    for k,v in dd.items():D.setdefault(k,v)
R['dunks']=D
# ---- board
S={'standard':'s','goblin':'g','demon':'d'}
b={'s':out['s'],'g':out['g'],'d':out['d']}
for k in b:
    for r in b[k]:
        t=tipof.get(fx(r[1]))
        r[6]='standard'
        if t:r[3]=t
        else:r[3]=None
    b[k]=[r for r in b[k] if r[3]]
pp=out['pp'];json.dump(pp,open('pp22.json','w'))
DK=collections.Counter()
for k,v in D.items():DK[k.split('|')[0]]+=1
n2id={nm(a[1]):a[0] for a in R['ro']}
keepD={r[0] for k in b for r in b[k] if r[4]=='Dunks' and DK.get(n2id.get(nm(r[0])),0)>=3}
print('dunk players kept',len(keepD))
for k in 'sgd':
    R2=dict(R);R2['board']=[x for x in b[k] if x[4]!='Dunks'];json.dump(R2,open(f'raw22{k}.json','w'))
    R3=dict(R);R3['board']=[x for x in b[k] if x[4]=='Dunks'];json.dump(R3,open(f'raw22{k}D.json','w'))
C='/home/claude/joshpicks/code/'
procs=[]
for k in 'sgd':
    procs.append(subprocess.Popen(['python3',C+('score_v9b.py' if k=='s' else 'score_v9a.py'),f'raw22{k}.json','gm30b.json',f'out22{k}.json',f'games22{k}.json',ASOF],stdout=subprocess.PIPE,stderr=subprocess.STDOUT))
    procs.append(subprocess.Popen(['python3',C+'score_v6.py',f'raw22{k}D.json','gm30b.json',f'out22{k}D.json',f'games22{k}D.json',ASOF],stdout=subprocess.PIPE,stderr=subprocess.STDOUT))
for p in procs:
    o=p.communicate()[0].decode()[-300:]
    if p.returncode:print('FAIL',p.args[1],o);sys.exit(1)
print('scored')
logs=collections.defaultdict(list);acc=collections.defaultdict(lambda:[0]*6);name2id={nm(a[1]):a[0] for a in R['ro']}
for eid,dt,teams,rows in R['g']:
    for r in rows:
        name2id.setdefault(nm(r[1]),r[0])
        if r[4]>0:
            logs[r[0]].append(dt[:10]);a=acc[r[0]];a[0]+=r[17];a[1]+=r[11];a[2]+=r[12];a[3]+=r[6];a[4]+=r[4];a[5]+=1
def dts(n): return ','.join(d[5:] for d in sorted(logs.get(name2id.get(nm(n)),[]),reverse=True)[:10])
def sav(n):
    a=acc.get(name2id.get(nm(n)))
    return ','.join('%g'%round(x/a[5],1) for x in a[:5])+',%d'%a[5] if a else ''
def load(k):
    o=json.load(open(f'out22{k}.json'))
    o['rows']+=[r for r in json.load(open(f'out22{k}D.json'))['rows'] if r[0] in keepD]
    o['rows']=[r[:29]+[dts(r[0])] for r in o['rows']]
    return o
Sm=load('s');json.dump(Sm,open('out22s_all.json','w'),separators=(',',':'))
subprocess.run(['python3',C+'apply_v6.py','out22s_all.json','props22.json','/home/claude/pp8/graded_v17.json'],check=True)
subprocess.run(['python3','/home/claude/pp3/gen_sug.py','props22.json','sug22.json'],check=True,capture_output=True)
Pj=json.load(open('props22.json'))
for r in Pj['rows']:r.append(sav(r[0]))
Pj['asOf']=ASOF;Pj['pulled']=PULLED
json.dump(Pj,open('pp_props_new.json','w'),separators=(',',':'))
std={}
for r in Pj['rows']:std.setdefault((r[0],r[4]),r[5])
for k,name in (('g','goblins'),('d','demons')):
    o=load(k);rows=[]
    for r in o['rows']:
        if r[7]!='More':continue
        p=pp.get(f'{r[0]}|{r[4]}|{r[5]}')
        if p is None:continue
        rows.append(r[:29]+[p,r[8]-p,std.get((r[0],r[4])),r[29]])
    json.dump({'asOf':ASOF,'pulled':PULLED,'rows':rows},open(f'pp_{name}_new.json','w'),separators=(',',':'))
    print(name,len(rows))
gm=json.load(open('games22s.json'));gm['asOf']=ASOF;json.dump(gm,open('pp_games_new.json','w'),separators=(',',':'))
print(len(Pj['rows']),Pj['outs'])
