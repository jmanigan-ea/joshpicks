import json,re
CODES=['Points','Rebounds','Assists','Pts+Rebs+Asts','Pts+Rebs','Pts+Asts','Rebs+Asts','3-PT Made','3-PT Attempted','FG Made','FG Attempted','Free Throws Made','Free Throws Attempted','Two Pointers Made','Two Pointers Attempted','Steals','Blocked Shots','Blks+Stls','Turnovers','Personal Fouls','Fantasy Score','Offensive Rebounds','Defensive Rebounds','Dunks']
pull=open('pull24.txt').read()
s=[];g=[];d=[];pp={};inj=[];games=[];asof=None
tok=re.compile(r'^([a-x])(\d+(?:\.\d+)?)(?:([gd])(\d+))?$')
for ln in pull.split('\n'):
    if not ln.strip():continue
    f=ln.split('|')
    if f[0]=='A':asof=f[1]
    elif f[0]=='G':games.append({'id':f[1],'home':f[2],'away':f[3],'tipUTC':f[4]})
    elif f[0]=='I':inj.append([f[1],f[2],f[3],'',None])
    elif f[0]=='P':
        name,team,opp,tm,toks=f[1],f[2],f[3],f[4],f[5]
        iso='2026-'+tm[:5]+'T'+tm[6:]+':00Z'
        for t in toks.split():
            m=tok.match(t); assert m,(ln[:60],t)
            c,line,kind,prob=m.groups();stat=CODES[ord(c)-97];line=float(line)
            if kind is None:
                s.append([name,team,opp,iso,stat,line,'standard','Full game','active',False])
            else:
                row=[name,team,opp,iso,stat,line,'goblin' if kind=='g' else 'demon','Full game','active',False]
                (g if kind=='g' else d).append(row);pp[f'{name}|{stat}|{line}']=int(prob)
print(len(s),len(g),len(d),len(pp),len(inj),len(games),asof)
json.dump({'out':{'s':s,'g':g,'d':d,'pp':pp},'ro':[],'inj':inj,'hist':{},'dunks':[],'games':games,'asof':asof},open('pay24.json','w'))
