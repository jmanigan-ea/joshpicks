# v12 concentration guards, run after tier_v11. usage: tier_v12.py props.json
# 1 max 3 High/Medium per game (best score first)  2 max 12 High/day (extras -> Medium)  3 High -> Medium when 4+ of the team's players are out
import json,sys,collections
f=sys.argv[1];d=json.load(open(f))
outs=d.get('outs',{})
def sc(r):return 0.40*r[8]+0.25*r[12]+0.15*r[11]+0.20*r[13]
c=collections.Counter()
hm=sorted([r for r in d['rows'] if r[16] in('High','Medium')],key=lambda r:-sc(r))
gc=collections.Counter();hi=0
for r in hm:
    g=tuple(sorted((r[1],r[2])))
    if gc[g]>=3:
        r[16]='Low';r[17]=(r[17]+'; ' if r[17] else '')+'Capped: game already has 3 higher-scoring picks';c['game']+=1;continue
    gc[g]+=1
    if r[16]=='High' and len(outs.get(r[1],[]))>=4:
        r[16]='Medium';r[17]=(r[17]+'; ' if r[17] else '')+'Depleted roster: %d teammates out, capped at Medium'%len(outs[r[1]]);c['depleted']+=1
    if r[16]=='High':
        hi+=1
        if hi>12:r[16]='Medium';c['dailyHigh']+=1
json.dump(d,open(f,'w'),separators=(',',':'))
print(dict(c),collections.Counter(r[16] for r in d['rows']),collections.Counter((r[16],r[7]) for r in d['rows'] if r[16]!='Low'))
