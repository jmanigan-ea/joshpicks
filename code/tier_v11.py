# v11 side-neutral tiers. usage: tier_v11.py props.json
# score = 0.40*shown prob + 0.25*L10 hit + 0.15*L5 hit + 0.20*season hit (all for the pick's own side). More and Less treated identically.
# eligible: no blocking flag, >=15 games, projection side agrees with L10 and season (both >=50).
# tiers by score: High >=64, Medium >=60. Teammate-out is no longer a tier factor (boost lives inside the projection only).
import json,sys,collections
f=sys.argv[1];d=json.load(open(f))
BAD=('Out','Day-To-Day','Small sample','Large gap','Watch stat','Role change','Low minutes','Minutes shift','Injury report','New team','Weak stat','Returning:')
c=collections.Counter();S=[]
for r in d['rows']:
    fl=r[17] or '';r[16]='Low'
    if any(b in fl for b in BAD) or (r[14] or 0)<15 or None in (r[11],r[12],r[13]):continue
    if r[12]<50 or r[13]<50:continue
    sc=0.40*r[8]+0.25*r[12]+0.15*r[11]+0.20*r[13]
    S.append((sc,r))
    t='High' if sc>=64 else 'Medium' if sc>=60 else 'Low'
    r[16]=t
# correlated stat lines on one player: keep each player's best 2 High/Medium, demote the rest to Low
seen=collections.Counter()
for sc,r in sorted(S,key=lambda x:-x[0]):
    if r[16]=='Low':continue
    seen[r[0]]+=1
    if seen[r[0]]>2:r[16]='Low';r[17]=(r[17]+'; ' if r[17] else '')+'Capped: player already has 2 higher-scoring picks today'
    else:c[(r[16],r[7])]+=1
json.dump(d,open(f,'w'),separators=(',',':'))
print(sorted(c.items()),collections.Counter(r[16] for r in d['rows']))
