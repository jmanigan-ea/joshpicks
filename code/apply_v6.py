# v6 re-tier. Run on a freshly scored props file before publishing: python3 apply_v6.py in.json out.json graded.json
import json,sys,collections
src,dst,gr=sys.argv[1:4]
D=json.load(open(src));G=json.load(open(gr))['rows']
st=collections.defaultdict(lambda:[0,0])
for r in G:
    if r[8] in('HIT','MISS'):st[r[2]][1]+=1;st[r[2]][0]+=r[8]=='HIT'
weak={s:(h,n) for s,(h,n) in st.items() if n>=30 and h/n<0.47}
HARD=('Out ','Out,','Out;','Day-To-Day','Small sample')
cnt=collections.Counter()
for r in D['rows']:
    f=r[17] or ''
    hard=f.startswith('Out') or any(k in f for k in HARD[3:]) or 'is out tonight' in f.split(';')[0] and r[0] in ()
    if r[4] in weak and 'Weak stat' not in f:
        h,n=weak[r[4]];f=(f+'; ' if f else '')+f"Weak stat: {r[4]} has hit only {h} of {n} graded picks"
        r[17]=f
    if r[7]=='Less' and 'Teammate out' in f and r[19]:
        try:
            l10=float(r[19].split('/')[1])
        except Exception:
            l10=None
        if l10 is not None and r[5]>l10*1.25 and 'Blended into the projection' not in f:
            m=f.split('Teammate out: ')[1].split(' is out')[0] if 'Teammate out: ' in f else 'A teammate'
            f=(f+'; ' if f else '')+f"Role change: {m} is out and the line is far above his recent average, so his averages do not apply"
            r[17]=f;r[8]=50;r[9]=0;r[10]=0;cnt['NoRead']+=1
    if r[7]=='Less' and 'Star teammate out' in f and 'Role change' not in f and (r[5]-r[6])<0.08*r[5]:
        m=f.split('Teammate out: ')[1].split(' is out')[0].split(' are out')[0] if 'Teammate out: ' in f else 'A teammate'
        f=(f+'; ' if f else '')+f"Role change: {m} out means more volume for him, and the projection is not clearly under the line, so no Less call"
        r[17]=f;r[8]=50;r[9]=0;r[10]=0;cnt['NoReadStar']+=1
    p=r[8]
    c='High' if p>=65 else 'Medium' if p>=60 else 'Low'
    if hard or 'Weak stat' in f or (r[7]=='Less' and 'Teammate out' in f):c='Low'
    if 'Returning:' in f and r[7]=='More':c={'High':'Medium','Medium':'Low'}.get(c,c)
    r[16]=c;cnt[c]+=1
json.dump(D,open(dst,'w'),separators=(',',':'))
print(dict(cnt),'weak stats:',weak)
