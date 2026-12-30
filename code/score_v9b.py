# JoshPicks v6 pipeline (Python). python3 score_v6.py raw.json games.json out_props.json out_games.json asof
import json,sys,math,collections,unicodedata,datetime
raw,gj,outp,outg,asof=sys.argv[1:6]
R=json.load(open(raw));GM=json.load(open(gj))  # GM: [{home,away,tipUTC}]
def nm(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').lower().replace('.','').replace("'",'').replace('’','').strip()
ALIAS={'bobby portis jr':'bobby portis'}
FIX={'SA':'SAS','NY':'NYK','GS':'GSW','NO':'NOP','WSH':'WAS','UTAH':'UTA'}
fx=lambda a:FIX.get(a,a)
# ---- logs & team totals
logs=collections.defaultdict(list)   # id -> list of game dicts
SKIP={}
tgames=collections.defaultdict(list) # team -> list of (date, set(player ids with min>0), totals, opp totals, opp)
name2id={};id2team={}
for a in R['ro']:
    name2id[nm(a[1])]=a[0];id2team[a[0]]=fx(a[2])
K=['min','fgm','fga','tpm','tpa','ftm','fta','reb','ast','blk','stl','pf','to','pts','oreb']
LASTL={}
for eid,dt,teams,rows in R['g']:
    date=dt[:10]
    ldate=(datetime.datetime.fromisoformat(dt.replace('Z','+00:00'))-datetime.timedelta(hours=6)).date().isoformat()
    for _t in teams:LASTL[fx(_t)]=max(LASTL.get(fx(_t),''),ldate)
    tot={}
    for r in rows:
        t=fx(r[2]);d=tot.setdefault(t,collections.Counter())
        for k,v in zip(K,r[4:]):d[k]+=v
    ts=list(tot)
    if len(ts)<2:continue
    for t in ts:
        o=[x for x in ts if x!=t][0]
        ids=set(r[0] for r in rows if fx(r[2])==t and r[4]>0)
        tgames[t].append((date,ids,tot[t],tot[o],o))
    for r in rows:
        t=fx(r[2]);o=[x for x in ts if x!=t][0]
        if r[4]<=0:continue
        g=dict(zip(['id','name','team','st']+K,r));g['team']=t;g['date']=date;g['opp']=o;g['eid']=eid
        logs[r[0]].append(g)
        name2id.setdefault(nm(r[1]),r[0]);id2team.setdefault(r[0],t)
for k in logs:logs[k].sort(key=lambda g:g['date'],reverse=True)
for t in tgames:tgames[t].sort(key=lambda x:x[0])
def poss(a,b):return a['fga']-a['oreb']+a['to']+0.44*a['fta']
T={}
for t,gs in tgames.items():
    P=sum((poss(a,b)+poss(b,a))/2 for _,_,a,b,_ in gs)
    own=collections.Counter();alw=collections.Counter()
    for _,_,a,b,_ in gs:own.update(a);alw.update(b)
    T[t]={'g':len(gs),'poss':P,'own':own,'alw':alw}
teams=list(T)
FN={'Points':lambda g:g['pts'],'Rebounds':lambda g:g['reb'],'Assists':lambda g:g['ast'],'Pts+Rebs+Asts':lambda g:g['pts']+g['reb']+g['ast'],'Pts+Rebs':lambda g:g['pts']+g['reb'],'Pts+Asts':lambda g:g['pts']+g['ast'],'Rebs+Asts':lambda g:g['reb']+g['ast'],'3-PT Made':lambda g:g['tpm'],'3-PT Attempted':lambda g:g['tpa'],'FG Made':lambda g:g['fgm'],'FG Attempted':lambda g:g['fga'],'Free Throws Made':lambda g:g['ftm'],'Free Throws Attempted':lambda g:g['fta'],'Two Pointers Made':lambda g:g['fgm']-g['tpm'],'Two Pointers Attempted':lambda g:g['fga']-g['tpa'],'Steals':lambda g:g['stl'],'Blocked Shots':lambda g:g['blk'],'Blks+Stls':lambda g:g['blk']+g['stl'],'Turnovers':lambda g:g['to'],'Personal Fouls':lambda g:g['pf'],'Fantasy Score':lambda g:g['pts']+1.2*g['reb']+1.5*g['ast']+3*g['blk']+3*g['stl']-g['to'],'Offensive Rebounds':lambda g:g['oreb'],'Defensive Rebounds':lambda g:g['reb']-g['oreb']}
WATCH={'Offensive Rebounds','Defensive Rebounds','Blocked Shots','Two Pointers Attempted','FG Attempted','Assists'}
mean=lambda a:sum(a)/len(a)
# Volume lift when a rotation teammate is out. Calibrated on 2,824 season player-games (one 26+ min teammate out: points +10%, assists +11%, FGA +10%, rebounds about +2%).
LIFT={'Points':.10,'Rebounds':.02,'Assists':.11,'Pts+Rebs+Asts':.08,'Pts+Rebs':.07,'Pts+Asts':.10,'Rebs+Asts':.05,'3-PT Made':.07,'3-PT Attempted':.07,'FG Made':.09,'FG Attempted':.10,'Free Throws Made':.12,'Free Throws Attempted':.14,'Two Pointers Made':.09,'Two Pointers Attempted':.11,'Turnovers':.09,'Steals':.03,'Blocked Shots':.03,'Blks+Stls':.03,'Personal Fouls':.03,'Fantasy Score':.08,'Offensive Rebounds':.03,'Defensive Rebounds':.02}
def sd(a):
    m=mean(a);return math.sqrt(mean([(x-m)**2 for x in a]))
def Phi(z):return 0.5*(1+math.erf(z/math.sqrt(2)))
def pois(l,k):
    s=0;t=math.exp(-l)
    for i in range(k+1):s+=t;t*=l/(i+1)
    return s
posG=lambda a:T[a]['poss']/T[a]['g']
lgPace=mean([posG(a) for a in teams])
def lgRate(f):
    n=sum(f(T[a]['alw']) for a in teams);d=sum(T[a]['poss'] for a in teams);return n/d*100
def oppRate(a,f):return f(T[a]['alw'])/T[a]['poss']*100
W=lambda s:0.25 if s in('Personal Fouls','Steals','Blks+Stls') else 0 if s=='Blocked Shots' else 0.5
# ---- injuries
import os
for x in [y for y in os.environ.get('EXTRA_OUT','').split('|') if y]:
    R['inj'].append([x,'', 'Out','Added by Joshua',None])
today=asof[:10]
D=datetime.date.fromisoformat(today)
inj={}
for n,tn,stt,cm,iid in R['inj']:
    if nm(n) in inj and inj[nm(n)]['status']=='Out' and stt!='Out':continue
    inj[nm(n)]={'status':stt,'id':iid,'cm':cm}
outsBy=collections.defaultdict(list)  # team -> list of (id,name)
idname={}
for a in R['ro']:idname[a[0]]=a[1]
def lastdate(i):return logs[i][0]['date'] if logs.get(i) else None
for n,v in inj.items():
    if v['status']!='Out':continue
    i=name2id.get(n)
    if not i or not logs.get(i):continue
    team=id2team.get(i)
    gs=logs[i]
    recent=(D-datetime.date.fromisoformat(gs[0]['date'])).days<=21
    # v10: a long-term Out starter still counts (his games missed are the 'without' sample); no 21-day rule
    if mean([g['min'] for g in gs])>=10 and len(gs)>=3:outsBy[team].append(i)
# ---- rest & net
last={};
for t,gs in tgames.items():
    last[t]=max(g[0] for g in gs)
def rest(t):
    return max((D-datetime.date.fromisoformat(LASTL.get(t,last[t]))).days-1,0)
def net(t):
    s=T[t];return round((s['own']['pts']-s['alw']['pts'])/s['poss']*100,1)
# rank of opponent allowed (1 = allows most)
def tipct(iso):
    d=datetime.datetime.fromisoformat(iso.replace('Z','+00:00'))-datetime.timedelta(hours=6)
    h=d.hour;m=d.minute;ap='AM' if h<12 else 'PM';h12=h%12 or 12
    return '%d:%02d %s'%(h12,m,ap),d.date()
rows=[];seen=set()
for b in R['board']:
    name,team,opp,starts,stat,line,odds,period,status,ing=b
    if odds!='standard' or period!='Full game' or stat not in FN or status!='active' or ing:continue
    team=fx(team);opp=fx(opp)
    tip,gd=tipct(starts)
    if (gd-D).days>0:continue
    key=(name,stat,line)
    if key in seen:continue
    seen.add(key)
    n=ALIAS.get(nm(name),nm(name));pid=name2id.get(n)
    if not pid or pid not in logs:
        SKIP.setdefault(name,0);continue
    ij=inj.get(n)
    if ij and ij['status']=='Out':continue
    games=logs[pid];games=[g for g in games if g['team']==games[0]['team'] or True]
    if len(games)<3 or team not in T or opp not in T:
        if len(games)<3:SKIP[name]=len(games)
        continue
    f=FN[stat];v=[f(g) for g in games]
    S=mean(v);L10=mean(v[:10]);L5=mean(v[:5]);base=0.4*S+0.35*L10+0.25*L5
    lr=lgRate(f);ofac=1+W(stat)*(oppRate(opp,f)/lr-1) if lr else 1
    pfac=1+0.4*(((posG(opp)+posG(team))/2)/lgPace-1)
    ms=mean([g['min'] for g in games]);m5=mean([g['min'] for g in games[:5]])
    mates=[i for i in outsBy.get(team,[]) if i!=pid]
    use=0;flags=[];wtxt=''
    if mates:
        mnames=[idname.get(i,'?') for i in mates];mj=' and '.join([', '.join(mnames[:-1]),mnames[-1]]) if len(mnames)>1 else mnames[0]
        # rule boost
        vac=sum(mean([f(g) for g in logs[i]]) for i in mates)
        rot=[x for x in set(g['id'] for tg in tgames[team][-10:] for g in [{'id':j} for j in tg[1]]) if x not in mates]
        SM=sum(mean([g['min'] for g in logs[x][:10]]) for x in rot if logs.get(x)) or 240
        rule=vac*0.5*(ms/SM)
        # with/without split
        tg={t[0]:t[1] for t in tgames[team]}
        wo=[g for g in games if g['team']==team and g['date'] in tg and all(i not in tg[g['date']] for i in mates)]
        wi=[g for g in games if g['team']==team and g['date'] in tg and all(i in tg[g['date']] for i in mates)]
        nw=len(wo);w=0.6 if nw>=5 else 0.3 if nw>=3 else 0
        delta=0
        if nw>=1 and wi:
            delta=mean([f(g) for g in wo])-mean([f(g) for g in wi]);cap=0.4*S;delta=max(-cap,min(cap,delta))
        wts=[1.0 if (logs.get(i) and mean([g['min'] for g in logs[i][:10]])>=26) else 0.2 if (logs.get(i) and mean([g['min'] for g in logs[i][:10]])>=20) else 0 for i in mates]
        nstar=sum(1 for x in wts if x==1.0)
        # a teammate who already missed most of the last 10 games is mostly in the averages already: scale the lift 50% to 100% by how recently he left
        last10=tgames[team][-10:]
        pres=[(sum(1 for tg_ in last10 if i in tg_[1])/len(last10) if last10 else 1) for i in mates]
        wts=[x*(0.5+0.5*p) for x,p in zip(wts,pres)]
        eff=sum(wts);eff=1+1.6*(eff-1) if eff>1 else eff
        liftp=min(LIFT.get(stat,0.05)*eff*0.67,0.35)  # v8: injury lift cut by a third (Dec 15: star-out picks came in 1.1 under projection)
        liftb=base*ofac*pfac*liftp
        use=w*delta+(1-w)*max(rule,liftb)
        # v11: teammate-out boost halved; counts fully only when the game is expected to be close (backtest: boost added no hit rate, blowouts erase it)
        use*=1.0 if abs(net(team)-net(opp))<=4 else 0.5
        flags.append('Teammate out: %s %s out tonight, so %s role may change'%(mj,'is' if len(mates)==1 else 'are','his' if len(mates)==1 else 'his'))
        if nw>=1 and wi:
            flags.append('Without %s he averaged %.1f %s in %d games, and %.1f in the %d games with him. Blended into the projection at %d%% weight'%(mj,mean([f(g) for g in wo]),stat,nw,mean([f(g) for g in wi]),len(wi),round(w*100)))
        if nstar:flags.append('Star teammate out: %d rotation star%s (26+ min) out, volume lift +%d%% built in'%(nstar,'' if nstar==1 else 's',round(liftp*100)))
        if nw<3:flags.append('Small split: only %d game%s without %s, too few to trust'%(nw,'' if nw==1 else 's',mj))
    # v9: returning key teammate. Averages built while he was out overstate the role once he is back.
    outs_t={i for i in outsBy.get(team,[])};base0=base
    tgl=tgames[team];tgd={t[0]:t[1] for t in tgl}
    for r_id in {x for tg_ in tgl for x in tg_[1]}:
        if r_id==pid or r_id in outs_t or r_id not in logs or id2team.get(r_id)!=team:continue
        _ri=inj.get(nm(idname.get(r_id,'')))
        if _ri:continue  # listed out or day-to-day: not a confirmed return
        if not any(r_id in t_[1] for t_ in tgl[-2:]):continue  # must have played in one of the last 2 games
        rg=[g for g in logs[r_id] if g['min']>=15]
        if len(rg)<2 or mean([g['min'] for g in rg])<24:continue
        if r_id not in {j for tg_ in tgl[-3:] for j in tg_[1]} and False:continue
        # must be on tonight's team and have been absent for a good part of the season
        miss=sum(1 for t_ in tgl if r_id not in t_[1]);l10m=sum(1 for t_ in tgl[-10:] if r_id not in t_[1])
        if miss<0.3*len(tgl) or l10m<3:continue
        wi_r=[g for g in games if g['date'] in tgd and r_id in tgd[g['date']]]
        wo_r=[g for g in games if g['date'] in tgd and r_id not in tgd[g['date']]]
        if len(wo_r)<3:continue
        nR=len(wi_r);rv=mean([f(g) for g in logs[r_id] if g['min']>=15])
        drop=rv*0.5*(ms/(SM_ if (SM_:=240) else 240))*0.67
        est=base-drop
        if nR:
            wt=min(nR,5)/5*0.5;est=wt*mean([f(g) for g in wi_r])+(1-wt)*est
        est=min(est,base);est=max(est,base0*0.88)
        if est<base:
            flags.append('Returning: %s is back after missing %d of the last %d team games. Only %d of his %d games were with him, so the projection is cut from %.1f to %.1f for his return'%(idname.get(r_id,'?'),l10m,min(10,len(tgl)),nR,len(games),base,est))
            base=est
    proj=base*ofac*pfac+use
    # v14: matchup history blended into the projection. gap = his average vs tonight's opponent this season minus his season average, shrunk by n/(n+4), half weight, capped at 10% of projection
    vs0=[g for g in games if g['opp']==opp]
    mm=0.0
    if vs0:
        n0=len(vs0);mm=0.5*(mean([f(g) for g in vs0])-S)*n0/(n0+4);cp=0.10*abs(proj);mm=max(-cp,min(cp,mm))
        proj+=mm
    if stat in ('Fantasy Score','FG Attempted'):proj=line+(proj-line)*0.75  # v8: these ran high on Dec 15
    sdv=max(sd(v[:20]),0.7);fl=math.floor(line)
    if proj<6 and stat in('Steals','Blocked Shots','Blks+Stls','Turnovers','3-PT Made','Free Throws Made','Personal Fouls','Two Pointers Made'):pM=1-pois(max(proj,0.05),fl)
    else:pM=1-Phi((fl+0.5-proj)/sdv)
    rawP=max(pM,1-pM);side='More' if pM>=0.5 else 'Less'
    shr=0.5+(rawP-0.5)*0.5
    cov=lambda arr:round(100*sum(1 for q in arr if (q>line if side=='More' else q<line))/len(arr)) if arr else None
    fl2=[]
    if ij:fl2.append('Day-To-Day, may be limited')
    if len(v)<10:fl2.append('Small sample (%d games)'%len(v))
    if ms<18:fl2.append('Low minutes (averages %d)'%round(ms))
    if abs(m5-ms)>=4:fl2.append('Minutes shift (L5 %d vs season %d)'%(round(m5),round(ms)))
    if abs(proj-line)/max(line,1)>0.3:fl2.append('Large gap, verify the line')
    if stat in WATCH:fl2.append('Watch stat: the model does not trust this stat type as much, treat the number with care')
    allflags='; '.join(fl2+flags)
    # opp rank
    alw={t:oppRate(t,f) for t in teams};rk=1+sum(1 for t in teams if alw[t]>alw[opp])
    # role
    stt=[g for g in games if g['st']];ben=[g for g in games if not g['st']]
    lab='starter' if len(stt)>=0.8*len(games) else 'bench' if len(stt)<=0.2*len(games) else 'mixed role'
    role='Started %d of %d games this season (%s), averages %d min.'%(len(stt),len(games),lab,round(ms))
    if stt and ben:role+=' Averages %.1f %s in the %d games he started and %.1f in the %d off the bench.'%(mean([f(g) for g in stt]),stat,len(stt),mean([f(g) for g in ben]),len(ben))
    elif stt:role+=' Averages %.1f %s as a starter.'%(mean([f(g) for g in stt]),stat)
    else:role+=' Averages %.1f %s off the bench.'%(mean([f(g) for g in ben]),stat)
    if mates:
        tg={t[0]:t[1] for t in tgames[team]}
        wo=[g for g in games if g['team']==team and g['date'] in tg and all(i not in tg[g['date']] for i in mates)]
        wi=[g for g in games if g['team']==team and g['date'] in tg and all(i in tg[g['date']] for i in mates)]
        if not wo:role+=' No games this season with all of %s out together; see the split by player below.'%mj
        for lbl,gg in((('Without '+mj,wo),('With them',wi)) if wo else ()):
            if gg:
                ss=[g for g in gg if g['st']];role+=' %s: started %d of %d games, %d min, averaging %.1f %s%s.'%(lbl,len(ss),len(gg),round(mean([g['min'] for g in gg])),mean([f(g) for g in gg]),stat,'' if not ss else ' (%.1f in the starts)'%mean([f(g) for g in ss]))
    # key-teammate split: one entry per star teammate (26+ min) who is out tonight
    ks=[]
    if mates:
        tg2={t[0]:t[1] for t in tgames[team]}
        for i in mates:
            if not(logs.get(i) and mean([g['min'] for g in logs[i][:10]])>=26):continue
            wo1=[g for g in games if g['team']==team and g['date'] in tg2 and i not in tg2[g['date']]]
            wi1=[g for g in games if g['team']==team and g['date'] in tg2 and i in tg2[g['date']]]
            if not wi1:continue
            ks.append([idname.get(i,'?'),len(wo1),round(mean([f(g) for g in wo1]),1) if wo1 else None,None,round(mean([g['min'] for g in wo1])) if wo1 else None,len(wi1),round(mean([f(g) for g in wi1]),1),round(mean([g['min'] for g in wi1])),[round(f(g),1) for g in wo1][:8]])
    # vs opp this season
    vs=[g for g in games if g['opp']==opp]
    vdate=vval=None
    if vs:vdate=vs[0]['date'][5:];vval=f(vs[0])
    # hist
    hs=[]
    H=R['hist'].get(name) or []
    cur=[(0,g['date'],f(g)) for g in vs]
    def hv(h):
        try:
            fg=[int(x) for x in str(h[3]).split('-')];tp=[int(x) for x in str(h[4]).split('-')];ft=[int(x) for x in str(h[5]).split('-')]
            d=dict(min=float(h[2] or 0),fgm=fg[0],fga=fg[1],tpm=tp[0],tpa=tp[1],ftm=ft[0],fta=ft[1],reb=int(h[6]),ast=int(h[7]),blk=int(h[8]),stl=int(h[9]),pf=int(h[10]),to=int(h[11]),pts=int(h[12]))
            return f(d) if d['min']>0 else None
        except Exception:return None
    byS={0:[x[2] for x in cur],2026:[],2025:[]}
    for h in H:
        val=hv(h)
        if val is not None and h[0] in byS:byS[h[0]].append(val)
    allv=[x for k in(0,2026,2025) for x in byS[k]]
    hist=''
    if allv:
        ov=sum(1 for x in allv if x>line)
        parts=[]
        for k,l in((0,'this season'),(2026,'last season'),(2025,'2 seasons ago')):
            if byS[k]:parts.append('%s %s'%(l,', '.join(('%g'%x) for x in byS[k])))
        hist='Vs %s: %d game%s, averaged %.1f %s, over %g in %d of %d (%s). Blended into the projection (%+.1f).'%(opp,len(allv),'' if len(allv)==1 else 's',mean(allv),stat,line,ov,len(allv),'; '.join(parts),mm)
    edge=abs(proj-line)
    rows.append([name,team,opp,tip,stat,line,round(proj,2),side,round(shr*100),round(edge,2),round(edge/max(line,0.1)*100,1),cov(v[:5]),cov(v[:10]),cov(v),len(v),rk,'Low',allflags,','.join(str(int(x)) if float(x).is_integer() else str(x) for x in v[:10]),'%g/%g/%g'%(round(S,1),round(L10,1),round(L5,1)),round(ms),vdate,vval,len(vs),','.join(g['opp'] for g in games[:10]),role,hist,';'.join('%s:%g'%(g['date'][5:],f(g)) for g in vs),json.dumps(ks,separators=(',',':'))])
# v10: injury report lists every Out player on tonight's teams (model-counted first, then others incl. no games this season)
TAB={'Hawks':'ATL','Celtics':'BOS','Nets':'BKN','Hornets':'CHA','Bulls':'CHI','Cavaliers':'CLE','Mavericks':'DAL','Nuggets':'DEN','Pistons':'DET','Warriors':'GSW','Rockets':'HOU','Pacers':'IND','Clippers':'LAC','Lakers':'LAL','Grizzlies':'MEM','Heat':'MIA','Bucks':'MIL','Timberwolves':'MIN','Pelicans':'NOP','Knicks':'NYK','Thunder':'OKC','Magic':'ORL','76ers':'PHI','Suns':'PHX','Trail Blazers':'POR','Kings':'SAC','Spurs':'SAS','Raptors':'TOR','Jazz':'UTA','Wizards':'WAS'}
_tt={fx(g['home']) for g in GM}|{fx(g['away']) for g in GM}
OUTS_ALL={t:[idname.get(i,'?') for i in l] for t,l in outsBy.items() if t in _tt}
_have={n for l in OUTS_ALL.values() for n in l}
for _n,_tn,_st,_cm,_iid in R['inj']:
    if _st!='Out' or _n in _have:continue
    _ab=next((v for k,v in TAB.items() if _tn.endswith(k)),None)
    if _ab in _tt:OUTS_ALL.setdefault(_ab,[]).append(_n);_have.add(_n)
json.dump({'asOf':asof,'skipped':['%s (%s)'%(k,'no games yet' if v==0 else '%d game%s this season'%(v,'' if v==1 else 's')) for k,v in sorted(SKIP.items())],'outs':OUTS_ALL,'rows':rows},open(outp,'w'),separators=(',',':'))
# games
gl=[]
for g in GM:
    h,a=g['home'],g['away']
    gl.append({'game':h+' / '+a,'home':h,'away':a,'tip':tipct(g['tipUTC'])[0],'net':{h:net(h),a:net(a)},'rest':{h:rest(h),a:rest(a)}})
json.dump({'asOf':asof,'games':gl},open(outg,'w'),separators=(',',':'))
print(len(rows),'rows',len({r[0] for r in rows}),'players',len(gl),'games')
