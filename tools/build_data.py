import csv, json, sys, collections, math
src = sys.argv[1]
tot = {}; adv = {}
def key(r): return (r['season'], r['player_id'], r['team'])
for r in csv.DictReader(open(src+'/totals_master.csv')):
    if r['lg']=='NBA' and 1980<=int(r['season'])<=2026: tot[key(r)]=r
for r in csv.DictReader(open(src+'/adv.csv')):
    if r['lg']=='NBA' and 1980<=int(r['season'])<=2026: adv[key(r)]=r
LGTS={}
_agg={}
for k,r in tot.items():
    if k[2] in ('TOT','2TM','3TM','4TM','5TM'): continue
    a=_agg.setdefault(k[0],[0,0,0]); a[0]+=float(r['pts'] or 0); a[1]+=float(r['fga'] or 0); a[2]+=float(r['fta'] or 0)
for se,(pt,fga,fta) in _agg.items(): LGTS[se]=pt/(2*(fga+.44*fta))
PBP={}
for r in csv.DictReader(open(src+'/pbp.csv')):
    if r['lg']!='NBA': continue
    PBP[(r['season'],r['player_id'],r['team'])]=r
names = {}
for r in csv.DictReader(open(src+'/teams.csv')):
    if r['lg']=='NBA': names[(r['season'],r['abbreviation'])]=r['team']
FR = {'SEA':'OKC','NJN':'BRK','CHH':'CHO','CHA':'CHO','VAN':'MEM','KCK':'SAC','SDC':'LAC','NOH':'NOP','NOK':'NOP','NOJ':'UTA','WSB':'WAS'}
def f(x, d=0.0):
    try: return float(x)
    except: return d
players=[]; pid_index={}
for k,r in tot.items():
    season,pid,team=k
    if team in ('TOT','2TM','3TM','4TM','5TM'): continue
    a=adv.get(k)
    if not a: continue
    mp=f(r['mp']); g=f(r['g'])
    if mp<250 or g<10: continue
    p36=36/mp
    bpm=f(a['bpm']); obpm=f(a['obpm']); dbpm=f(a['dbpm'])
    sh=250
    adj=lambda v,base:(v*mp+base*sh)/(mp+sh)
    bpm_a=adj(bpm,-3.5); obpm_a=adj(obpm,-2.5); dbpm_a=adj(dbpm,-1.0)
    per=f(a['per'],12)
    comp=0.65*bpm_a+0.35*(per-15)*0.45+0.15*(mp/g-24)
    pos=r['pos'].split('-')
    pos=[p for p in pos if p in ('PG','SG','SF','PF','C')] or ['SF']
    np_=list(pos)
    pb=PBP.get(k)
    if pb:
        for P_,col in zip(('PG','SG','SF','PF','C'),('pg_percent','sg_percent','sf_percent','pf_percent','c_percent')):
            if f(pb[col])>=8 and P_ not in np_: np_.append(P_)
    np_=[x for x in ('PG','SG','SF','PF','C') if x in np_]
    stats=dict(pts=f(r['pts'])/g, reb=f(r['trb'])/g, ast=f(r['ast'])/g, stl=f(r['stl'])/g, blk=f(r['blk'])/g, mpg=mp/g)
    usg=f(a['usg_percent'],18); astp=f(a['ast_percent']); trbp=f(a['trb_percent']); blkp=f(a['blk_percent']); stlp=f(a['stl_percent'])
    tsp=f(a['ts_percent'],.53); tpa36=f(r['x3pa'])*p36; tpp=f(r['x3p_percent'])
    tpa=f(r['x3pa']); tpm=f(r['x3p'])
    big=pos[0] in ('PF','C'); rel_ts=tsp-LGTS.get(season,.54)
    T={}
    if astp>=25: T['Playmaker']=astp/25
    if usg>=29 and astp<25: T['Volume scorer']=usg/29
    elif usg>=25 or stats['pts']>=17: T['Scorer']=max(usg/25,stats['pts']/17)
    if (tpa36>=3.5 and tpp>=max(.335,.355-(tpa36-3.5)*.004)) or (tpa36>=2.5 and tpp>=.385 and tpa>=80): T['Stretch big' if big else 'Shooter']=tpp/.355
    if rel_ts>=.045 and usg>=16: T['Efficient']=1+rel_ts*5
    if blkp>=3.5: T['Rim protector']=blkp/3.5
    if dbpm>=1.2 and (not big or (stlp>=2.0 and blkp>=2.5)): T['Perimeter D']=1+dbpm/3
    elif dbpm>=1.2 and big and 'Rim protector' not in T: T['Interior D']=1+dbpm/3
    if trbp>=(15 if big else 11): T['Rebounder']=trbp/(15 if big else 11)
    if obpm>=2.5 and dbpm>=1.5 and usg>=20: T['Two-way']=1.1
    tags=[k for k,v in sorted(T.items(),key=lambda kv:-kv[1])]
    ovr=round(max(40,min(99,70+2.4*comp)))
    off=round(max(35,min(99,70+2.6*obpm_a))); de=round(max(35,min(99,70+4.0*dbpm_a)))
    season_i=int(season)
    players.append(dict(id=f"{pid}-{season}-{team}", n=r['player'], y=season_i, t=team, f=FR.get(team,team), age=int(f(r['age'])),
        pos=pos, ovr=ovr, off=off, de=de, o=round(obpm_a,2), d=round(dbpm_a,2), u=round(usg,1), ap=round(astp,1), tp=round(trbp,1),
        gs=(round(f(r['gs'],-1)/g,2) if r['gs'] not in ('NA','') else -1), np=np_, ts=round(tsp,3), s=[round(stats[x],1) for x in ('pts','reb','ast','stl','blk','mpg')], mp=int(mp), tags=tags))
# team-season display names
teams={}
for p in players:
    kk=f"{p['y']}-{p['t']}"
    teams[kk]=names.get((str(p['y']),p['t']), p['t'])
# franchise display names per decade
fnames={}
for p in players:
    dec=(p['y']-1)//10*10  # season 1990 = 1989-90 belongs to 80s
    nm=teams[f"{p['y']}-{p['t']}"]
    fnames.setdefault(f"{p['f']}|{dec}",collections.Counter())[nm]+=p['mp']
fnames={k:c.most_common(1)[0][0] for k,c in fnames.items()}
keys=['id','n','y','t','f','age','pos','ovr','off','de','o','d','u','ap','tp','ts','s','mp','tags','gs','np']
out=dict(keys=keys, players=[[p[k] for k in keys] for p in players], teams=teams, franchises=fnames)
json.dump(out, open(sys.argv[2],'w'), separators=(',',':'))
print(len(players), 'player-seasons')
top=sorted(players,key=lambda p:-p['ovr'])[:15]
for p in top: print(p['n'],p['y'],p['t'],p['ovr'],p['off'],p['de'],p['tags'])
import statistics
# team net sanity: minute-weighted bpm sum
tn=collections.defaultdict(float)
for p in players: tn[(p['y'],p['t'])]+= (p['o']+p['d'])*p['mp']
