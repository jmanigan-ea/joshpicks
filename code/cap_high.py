import json,sys,collections
# usage: cap_high.py props.json [cap]; demotes High beyond cap per stat to Medium (keeps best calibrated)
f=sys.argv[1];cap=int(sys.argv[2]) if len(sys.argv)>2 else 3
d=json.load(open(f));by=collections.defaultdict(list)
for r in d['rows']:
    if r[16]=='High':by[r[4]].append(r)
n=0
for st,rs in by.items():
    rs.sort(key=lambda r:-r[8])
    for r in rs[cap:]:
        r[16]='Medium';n+=1
        note=f'Stat cap: only top {cap} High per stat'
        r[17]=(r[17]+'; ' if r[17] else '')+note
json.dump(d,open(f,'w'),separators=(',',':'));print('demoted',n)
