import json,sys
src,dst=sys.argv[1],sys.argv[2]
GOB=sys.argv[3] if len(sys.argv)>3 else None
P=json.load(open(src));rows=P['rows']
bad=['Small split','Large gap','Watch stat','Small sample','Low minutes','Minutes shift','Day-To-Day','Injury report','New team']
def ok(r):
    f=r[17]
    if any(b in f for b in bad):return False
    if r[7]=='Less' and 'Teammate out' in f:return False
    return r[14]>=10
def score(r):return r[8]+0.15*(r[12]-50)+0.10*(r[13]-50)+(8 if r[16]=='High' else 4 if r[16]=='Medium' else 0)
best={}
for r in rows:
    if ok(r) and (r[0] not in best or score(r)>score(best[r[0]])):best[r[0]]=r
pool=sorted(best.values(),key=score,reverse=True)
def leg(r):
    v=[float(x) for x in r[18].split(',')]
    cov=sum(1 for x in v if (x>r[5] if r[7]=='More' else x<r[5]))
    return [r[0],r[1],r[4],r[7],r[5],r[16],r[8],r[12],r[13],'L10 %d%%, season %d%%, %d of last 10 covered'%(r[12],r[13],cov)]
def probs(legs):
    ps=[l[6]/100 for l in legs];allh=1
    for p in ps:allh*=p
    dp=[1.0]
    for p in ps:
        nd=[0]*(len(dp)+1)
        for k,q in enumerate(dp):nd[k]+=q*(1-p);nd[k+1]+=q*p
        dp=nd
    n=len(ps);return round(allh*100,1),round((dp[n]+dp[n-1])*100,1)
def fix2(sel,rest):
    if len({r[1] for r in sel})>=2:return sel
    other=[r for r in rest if r[1]!=sel[0][1]]
    if not other:return sel
    sel=sel[:];low=min(range(len(sel)),key=lambda i:score(sel[i]));sel[low]=max(other,key=score);return sel
out=[]
for n in range(2,7):
    A=fix2(pool[:n],pool[n:]);rest=[r for r in pool if r not in A];B=fix2(rest[:n],rest[n:])
    for lab,sel,suf in(('Top picks',A,'A'),('Alternate',B,'B')):
        legs=[leg(r) for r in sel];a,m=probs(legs)
        out.append({'id':'S%d%s'%(n,suf),'size':n,'label':lab,'play':'Power' if n==2 else 'Flex','allHit':a,'missOne':m,'legs':legs})

if GOB:
    GP=json.load(open(GOB));bad_g=bad+['Weak stat','Goblin history','Out']
    def okg(r):
        f=r[17]
        return r[16] in('High','Medium') and not any(b in f for b in bad_g) and not (r[7]=='Less') and r[14]>=10
    scg=lambda r:r[8]+0.10*(r[12]-50)+0.05*(r[13]-50)
    bg={}
    for r in GP['rows']:
        if okg(r) and (r[0] not in bg or scg(r)>scg(bg[r[0]])):bg[r[0]]=r
    gpool=sorted(bg.values(),key=scg,reverse=True)
    for n in range(2,7):
        A=fix2(gpool[:n],gpool[n:]);rest_=[r for r in gpool if r not in A];Bq=fix2(rest_[:n],rest_[n:])
        for lab,sel,suf in(('Goblin top picks',A,'A'),('Goblin alternate',Bq,'B')):
            if len({r[1] for r in sel})<2 or len(sel)<n:continue
            legs=[leg(r) for r in sel];a,m=probs(legs)
            out.append({'id':'G%d%s'%(n,suf),'size':n,'label':lab,'play':'Goblin','allHit':a,'missOne':m,'legs':legs})
json.dump({'asOf':P['asOf'],'note':'x','tickets':out},open(dst,'w'),separators=(',',':'))
for t in out:print(t['id'],t['allHit'],t['missOne'],[l[0].split()[-1][:6]+l[3][0]+l[1] for l in t['legs']])
