# v9.1: usage boost no longer drives tiers. usage: tier_fix.py props.json
# 1) More + Teammate out -> Low (backtest: High 42%, Medium 47%, no edge over no-teammate picks)
# 2) Less, no blocking flag (teammate out allowed), shown prob >=61 -> High, 58-60 -> Medium (backtest 62% / 59%)
import json,sys,collections
f=sys.argv[1];d=json.load(open(f))
BAD=('Out','Day-To-Day','Small sample','Large gap','Watch stat','Role change','Low minutes','Minutes shift','Injury report','New team','Weak stat')
c=collections.Counter()
for r in d['rows']:
    fl=r[17] or ''
    if r[7]=='More' and 'Teammate out' in fl and r[16]!='Low':
        r[16]='Low';r[17]=(fl+'; ' if fl else '')+'Usage boost: teammate-out More picks have no edge, capped Low';c['more_cap']+=1
    elif r[7]=='Less' and not any(b in fl for b in BAD) and r[14]>=15:
        t='High' if r[8]>=61 else 'Medium' if r[8]>=58 else None
        if t and r[16]=='Low':r[16]=t;c['less_'+t]+=1
json.dump(d,open(f,'w'),separators=(',',':'));print(dict(c),collections.Counter(r[16] for r in d['rows']))
