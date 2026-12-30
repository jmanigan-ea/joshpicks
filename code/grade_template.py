import json,unicodedata,collections
def nm(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').lower().replace('.','').replace("'",'').replace('’','').strip()
DATE='2026-12-25'
box={};dk={};cur=None;ids={}
for ln in open('/home/claude/pp8/box25.txt'):
    ln=ln.rstrip('\n')
    if not ln.strip():continue
    if ln.startswith('#'):
        cur=ln[1:].split('|')[0];continue
    if cur not in ('401909097','401909098','401909099','401909100','401909101'):continue
    if ln.startswith('DUNKS|'):
        for k,v in json.loads(ln[6:]).items(): dk[k]=dk.get(k,0)+v
        continue
    f=ln.split('|');i,name,team,st,mn=f[0],f[1],f[2],int(f[3]),int(f[4]);n=list(map(int,f[5:]))
    fgm,fga,tpm,tpa,ftm,fta,reb,ast,stl,blk,to,pf,pts,oreb=n
    box[nm(name)]=dict(id=i,min=mn,pts=pts,reb=reb,ast=ast,stl=stl,blk=blk,to=to,pf=pf,fgm=fgm,fga=fga,tpm=tpm,tpa=tpa,ftm=ftm,fta=fta,oreb=oreb)
    ids[i]=nm(name)
def act(b,stat,pn):
    P,R,A=b['pts'],b['reb'],b['ast']
    m={'Points':P,'Rebounds':R,'Assists':A,'Pts+Rebs+Asts':P+R+A,'Pts+Rebs':P+R,'Pts+Asts':P+A,'Rebs+Asts':R+A,'3-PT Made':b['tpm'],'3-PT Attempted':b['tpa'],'FG Made':b['fgm'],'FG Attempted':b['fga'],'Free Throws Made':b['ftm'],'Free Throws Attempted':b['fta'],'Two Pointers Made':b['fgm']-b['tpm'],'Two Pointers Attempted':b['fga']-b['tpa'],'Steals':b['stl'],'Blocked Shots':b['blk'],'Blks+Stls':b['blk']+b['stl'],'Turnovers':b['to'],'Personal Fouls':b['pf'],'Fantasy Score':round(P+1.2*R+1.5*A+3*b['stl']+3*b['blk']-b['to'],1),'Offensive Rebounds':b['oreb'],'Defensive Rebounds':R-b['oreb']}
    if stat=='Dunks':
        return dk.get(b['id'],0)
    return m[stat]
PF={'props':'board25_props.json','goblins':'board25_gob.json','demons':'board25_dem.json'}
out=[];res={};rows=[];miss=set()
for f,tag in (('props','v11'),('goblins','goblin'),('demons','demon')):
    d=json.load(open(f'/home/claude/pp8/{PF[f]}'))
    for r in d['rows']:
        p,stat,line,side,prob,conf,flags=r[0],r[4],r[5],r[7],r[8],r[16],r[17]
        b=box.get(nm(p)) or box.get(nm(p).replace(' jr','').replace(' ii','').strip()) or box.get(nm(p)+' jr')
        if not b or b['min']==0:
            miss.add(p);res[(p,stat)]=[p,stat,None,1];continue
        a=act(b,stat,p);h='PUSH' if a==line else ('HIT' if (a>line if side=='More' else a<line) else 'MISS')
        t=tag
        if tag=='v11' and 'Role change' in (flags or ''): t='v11nr'
        res[(p,stat)]=[p,stat,a,1]
        rows.append([DATE,p,stat,line,side,conf,prob,a,h,t,flags,r[20],r[6],r[11],r[12],r[13],r[23],r[27]])
json.dump(rows,open('/home/claude/pp8/graded_rows_25.json','w'))
json.dump({'asOf':'2026-12-25T17:20:00Z','status':'final','rows':list(res.values())},open('/home/claude/pp8/results_final25.json','w'))
def rate(f):
    s=[x for x in rows if f(x) and x[8] in('HIT','MISS')];h=sum(x[8]=='HIT' for x in s);return f'{h}/{len(s)} {100*h/max(1,len(s)):.1f}%'
for tg in ('v11','v11nr','goblin','demon'):
    print(tg,rate(lambda x:x[9]==tg))
print('main (v11+v11nr)',rate(lambda x:x[9] in('v11','v11nr')))
for c in('High','Medium','Low'):print('main',c,rate(lambda x:x[9] in('v11','v11nr') and x[5]==c))
for s in('More','Less'):print('main',s,rate(lambda x:x[9] in('v11','v11nr') and x[4]==s))
print('rows',len(rows),'push',sum(x[8]=='PUSH' for x in rows),'dnp players',sorted(miss))
print('dunks rows',[(x[1],x[3],x[4],x[7],x[8],x[9]) for x in rows if x[2]=='Dunks'])
print('High/Med picks:');
for x in rows:
    if x[9] in('v11','v11nr') and x[5] in('High','Medium'): print(x[1],x[2],x[3],x[4],x[5],x[6],'->',x[7],x[8])
