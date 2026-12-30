# v14 High gate, run after tier_v13. usage: tier_v14.py props.json
# High is demoted to Medium when the player went the wrong way against tonight's opponent in every game this season (2+ games).
import json,sys,collections
f=sys.argv[1];d=json.load(open(f));c=collections.Counter()
for r in d['rows']:
    if r[16]!='High' or not r[27]:continue
    vs=[float(x.split(':')[1]) for x in r[27].split(';') if ':' in x]
    if len(vs)<2:continue
    line=r[5]
    wrong=all((v<=line) if r[7]=='More' else (v>=line) for v in vs)
    if wrong:
        r[16]='Medium';r[17]=(r[17]+'; ' if r[17] else '')+'Capped at Medium: went the wrong way in all %d games vs %s this season'%(len(vs),r[2]);c['demoted']+=1
json.dump(d,open(f,'w'),separators=(',',':'))
print(dict(c),collections.Counter(r[16] for r in d['rows']),[(r[0],r[4],r[5],r[7],r[8]) for r in d['rows'] if r[16]=='High'])
