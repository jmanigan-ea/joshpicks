# v10 calibration layer. Run after build: python3 apply_v10.py props.json goblins.json demons.json graded.json
# Main board: shown percent = 50/50 blend of a compressed model percent and the (stat, side) historical hit rate (shrunk).
# Tiers need the combo history to back them. Goblins: flag stats with a repeatable shortfall. Demons: demoted to Low except 3 stats.
import json,sys,collections
pf,gf,df,gr=sys.argv[1:5]
RAW=sys.argv[5] if len(sys.argv)>5 else None
import unicodedata
FIX={'SA':'SAS','NY':'NYK','GS':'GSW','NO':'NOP','WSH':'WAS','UTAH':'UTA'}
def nm(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').lower().replace('.','').replace("'",'').strip()
NEWTEAM={}  # player -> (games with current team, games before with other teams, other team)
def newteam(player,team):
    return NEWTEAM.get((nm(player),team))
if RAW:
    R=json.load(open(RAW));cnt=collections.defaultdict(collections.Counter);n2={nm(a[1]):a[0] for a in R['ro']};id2n={a[0]:nm(a[1]) for a in R['ro']}
    for eid,dt,ts,rows in R['g']:
        for r in rows:
            if str(r[0]).startswith('T_') or r[4]<=0:continue
            cnt[r[0]][FIX.get(r[2],r[2])]+=1
    for i,c in cnt.items():
        for t in c:
            others=sum(v for k,v in c.items() if k!=t)
            if others and c[t]<10:NEWTEAM[(id2n.get(i,''),t)]=(c[t],others,max((k for k in c if k!=t),key=lambda k:c[k]))

G=json.load(open(gr))['rows']
y=lambda r:1 if r[8]=='HIT' else 0
TAGS=('v9','v9nr','v7','v7nr','v6','v6nr')
main=[r for r in G if r[9] in TAGS and r[8] in('HIT','MISS')]
base=sum(map(y,main))/len(main)
c=collections.defaultdict(lambda:[0,0])
for r in main:c[(r[2],r[4])][0]+=y(r);c[(r[2],r[4])][1]+=1
K=40
cell={k:((h+K*base)/(n+K),h,n) for k,(h,n) in c.items()}
gob=[r for r in G if r[9]=='goblin' and r[8] in('HIT','MISS')]
gs=collections.defaultdict(lambda:[0,0,0.0])
for r in gob:a=gs[r[2]];a[0]+=y(r);a[1]+=1;a[2]+=r[6]/100
# goblin stats with a repeatable shortfall vs the shown probability (negative in both time splits)
GOB_WEAK={'FG Made','Offensive Rebounds','Free Throws Attempted','Two Pointers Attempted','Turnovers','Personal Fouls'}
DEM_OK={'3-PT Attempted','FG Attempted','Two Pointers Attempted'}
dem=[r for r in G if r[9]=='demon' and r[8] in('HIT','MISS')]
dh=sum(map(y,dem))/len(dem)
P=json.load(open(pf));cnt=collections.Counter()
for r in P['rows']:
    f=r[17] or '';k=(r[4],r[7]);cr,h,n=cell.get(k,(base,0,0))
    s=0.5+(r[8]/100-0.5)*0.6
    p=0.5*s+0.5*cr
    r[8]=round(p*100)
    note=f"Combo history: {r[4]} {r[7]} has hit {h} of {n}" if n>=30 else ''
    hist=h/n if n else None
    blocked=r[16]=='Low' and r[16]!='x'
    old=r[16]
    flagged=any(b in f for b in ('Out','Day-To-Day','Small sample','Weak stat','Large gap','Watch stat','Role change')) or (r[7]=='Less' and 'Teammate out' in f)
    nt=newteam(r[0],r[1])
    if nt:
        nn=f"New team: only {nt[0]} game{'s' if nt[0]!=1 else ''} with {r[1]} (previously {nt[2]}), so his averages may not apply"
        if nn not in f:r[17]=(f+'; ' if f else '')+nn;f=r[17]
        flagged=True
    conf='Low'
    if not flagged and n>=60:
        if p>=0.545 and hist>=0.55:conf='High'
        elif p>=0.525 and hist>=0.53:conf='Medium'
    if old=='Low' and flagged:conf='Low'
    if n>=60 and hist<0.46:
        conf='Low';note+=('; ' if note else '')+'Weak combo'
    if note and note not in f:r[17]=(f+'; ' if f else '')+note
    r[16]=conf;cnt[conf]+=1
P['calib']='v10: shown percent blends the model with each stat and side history; tiers need the history to back them'
json.dump(P,open(pf,'w'),separators=(',',':'))
print('main',dict(cnt),'base %.3f'%base)
for fn,tag in((gf,'goblin'),(df,'demon')):
    D=json.load(open(fn));cc=collections.Counter()
    for r in D['rows']:
        f=r[17] or '';st=r[4]
        nt=newteam(r[0],r[1])
        if nt:
            nn=f"New team: only {nt[0]} game{'s' if nt[0]!=1 else ''} with {r[1]} (previously {nt[2]}), so his averages may not apply"
            if nn not in f:r[17]=(f+'; ' if f else '')+nn;f=r[17]
        if tag=='goblin':
            a=gs.get(st)
            if st in GOB_WEAK:
                note=f"Goblin history: {st} goblins hit only {a[0]} of {a[1]}, below the shown percent" if a else 'Goblin history: weak stat'
                if note not in f:r[17]=(f+'; ' if f else '')+note
                r[16]='Low'
            elif nt:r[16]='Low'
            elif a and a[1]>=100 and a[0]/a[1]>=0.65 and r[8]>=60 and not any(b in f for b in ('Out','Day-To-Day','Small sample','Role change','Weak stat')):
                r[16]='High' if r[8]>=68 else 'Medium'
            else:r[16]='Low'
        else:
            if nt:r[16]='Low'
            if st not in DEM_OK:
                note=f"Demon history: demons hit {dh*100:.0f}% overall (shown about 51%), avoid"
                if note not in f:r[17]=(f+'; ' if f else '')+note
                r[16]='Low'
        cc[r[16]]+=1
    json.dump(D,open(fn,'w'),separators=(',',':'));print(tag,dict(cc))
