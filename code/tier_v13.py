# v13 High gate, run after tier_v12. usage: tier_v13.py props.json
# High needs L10 hit >=60 and season hit >=60 and no 'Teammate out' (usage boost) flag; otherwise demoted to Medium.
import json,sys,collections
f=sys.argv[1];d=json.load(open(f));c=collections.Counter()
for r in d['rows']:
    if r[16]!='High':continue
    fl=r[17] or ''
    why=[]
    if 'Teammate out' in fl:why.append('usage boost from a teammate out')
    if r[12] is None or r[12]<60:why.append('last 10 hit rate under 60')
    if r[13] is None or r[13]<60:why.append('season hit rate under 60')
    if why:
        r[16]='Medium';r[17]=(fl+'; ' if fl else '')+'Capped at Medium: '+', '.join(why);c['demoted']+=1
json.dump(d,open(f,'w'),separators=(',',':'))
print(dict(c),collections.Counter(r[16] for r in d['rows']),[(r[0],r[4],r[5],r[7],r[8]) for r in d['rows'] if r[16]=='High'])
