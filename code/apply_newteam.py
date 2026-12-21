# v9 model logic (no v10 calibration). Only adds the new-team flag (capped Low). usage: apply_newteam.py props goblins demons raw
import json,sys,collections,unicodedata
pf,gf,df,RAW=sys.argv[1:5]
FIX={'SA':'SAS','NY':'NYK','GS':'GSW','NO':'NOP','WSH':'WAS','UTAH':'UTA'}
nm=lambda s:''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').lower().replace('.','').replace("'",'').strip()
R=json.load(open(RAW));cnt=collections.defaultdict(collections.Counter);id2n={a[0]:nm(a[1]) for a in R['ro']};NT={}
for eid,dt,ts,rows in R['g']:
    for r in rows:
        if str(r[0]).startswith('T_') or r[4]<=0:continue
        cnt[r[0]][FIX.get(r[2],r[2])]+=1
for i,c in cnt.items():
    for t in c:
        o=sum(v for k,v in c.items() if k!=t)
        if o and c[t]<10:NT[(id2n.get(i,''),t)]=(c[t],max((k for k in c if k!=t),key=lambda k:c[k]))
for fn in(pf,gf,df):
    D=json.load(open(fn));n=0
    for r in D['rows']:
        x=NT.get((nm(r[0]),r[1]))
        if x:
            f=r[17] or '';note=f"New team: only {x[0]} game{'s' if x[0]!=1 else ''} with {r[1]} (previously {x[1]}), so his averages may not apply"
            r[17]=(f+'; ' if f else '')+note;r[16]='Low';n+=1
    json.dump(D,open(fn,'w'),separators=(',',':'));print(fn,'new-team flagged',n)
