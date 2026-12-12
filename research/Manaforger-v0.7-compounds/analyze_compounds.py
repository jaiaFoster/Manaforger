from pathlib import Path
import json,csv,math,itertools,io
import numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import rankdata
from scipy.ndimage import label,gaussian_filter,distance_transform_edt
from skimage.morphology import remove_small_objects
from skimage.measure import points_in_poly,approximate_polygon
from PIL import Image
import cairosvg
P=Path(__file__).resolve().parent; V=P.parent/'Manaforger-v0.6-motifs'
if not V.exists(): V=P/'previous'
R=json.loads((V/'motifs.json').read_text())['runes']; ids=list(R); N=len(ids); names={i:r['name'] for i,r in R.items()}; B=V/'baseline/Manaforger-v0.5-glyphs'
def save(f,d): (P/f).write_text(json.dumps(d,indent=2))
def csvout(f,rows):
 with (P/f).open('w',newline='') as g:
  w=csv.DictWriter(g,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def resample(p,n=20):
 if len(p)==1:return np.repeat(p,n,axis=0)
 d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; keep=np.r_[True,np.diff(d)>1e-8];p=p[keep];d=d[keep];t=np.linspace(0,d[-1],n);return np.column_stack([np.interp(t,d,p[:,j]) for j in range(2)])
def unit(x):return x/max(np.linalg.norm(x),1e-8)
def direction(p):
 if len(p)<2:return np.zeros(2)
 return np.linalg.svd(p-p.mean(0),full_matrices=False)[2][0]
def length(p):return np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
def kind(m):return {'compact_mark':0,'enclosure':1,'straight':2,'angular':3,'curved':4,'near_closed_curve':5}[m['type']]
def pairdesc(a,b):
 # Canonical pair ordering by type then length, independent of original path direction.
 if (kind(a),a.get('length',a.get('diameter',0)))>(kind(b),b.get('length',b.get('diameter',0))):a,b=b,a
 p,q=np.array(a['points']),np.array(b['points']); x,y=p.mean(0),q.mean(0); v=y-x; d=np.linalg.norm(v); span=max(np.linalg.norm(np.ptp(np.vstack([p,q]),axis=0)),1); u=unit(v); pa,qa=direction(p),direction(q); gap=cdist(p,q).min(); lp=a.get('length',a.get('diameter',math.sqrt(a.get('area',1)))); lq=b.get('length',b.get('diameter',math.sqrt(b.get('area',1))));
 # Scale-normalized relative layout, lengths, separation, axial alignment and curvature.
 z=[d/span,gap/span,np.log((lp+1)/(lq+1))/3, min(lp/span,3)/3,min(lq/span,3)/3,abs(pa@u),abs(qa@u),abs(pa@qa),a.get('chord_ratio',0),b.get('chord_ratio',0),min(a.get('absolute_turn_radians',0),8)/8,min(b.get('absolute_turn_radians',0),8)/8]
 return (kind(a),kind(b)),z,float(gap),float(d)
records={}; descriptors={}; counts={}; features=[]
for rid,r in R.items():
 ms=[m for m in r['motifs'] if m.get('scope')!='window']; arcs=[m for m in ms if m.get('scope')=='base']; dots=[m for m in ms if m['type']=='compact_mark']; loops=[m for m in ms if m['type']=='enclosure']; pp={m['id']:np.array(m['points']) for m in ms}; centers={k:v.mean(0) for k,v in pp.items()}; obs=[]; ds={};
 def add(k, members, **attrs):obs.append({'id':f'{rid}-K{len(obs)+1:03d}','type':k,'members':[m['id'] for m in members],**attrs,'status':'geometric candidate; semantic attribution not inferred'})
 # Native SVG mask reused with v0.6 settings to distinguish separate ink components.
 mask=remove_small_objects(gaussian_filter(np.asarray(Image.open(io.BytesIO(cairosvg.svg2png(url=str(V/r['svg']),output_width=240,output_height=240))).convert('RGBA'))[:,:,3]/255,1.1)>.44,min_size=8); labs,_=label(mask,np.ones((3,3))); near=distance_transform_edt(~mask,return_distances=False,return_indices=True); comp={}
 for a in arcs:
  p=np.clip(np.rint(pp[a['id']]*2.4).astype(int),0,239); ll=labs[near[0,p[:,1],p[:,0]],near[1,p[:,1],p[:,0]]]; comp[a['id']]=int(np.bincount(ll).argmax())
 for a,b in itertools.combinations(ms,2):
  key,z,gap,d=pairdesc(a,b)
  if gap<=18 and d<=65:ds.setdefault(key,[]).append((z,[a['id'],b['id']]))
 # Focal mark surrounded by boundary or arcs in multiple angular sectors.
 for dot in dots:
  c=centers[dot['id']]; enclosed=[l for l in loops if points_in_poly(c[None,:],pp[l['id']])[0]]
  for l in enclosed:add('enclosed_focal_point',[dot,l],center=c.tolist())
  surrounding=[]; sectors=set()
  for a in arcs:
   p=pp[a['id']]-c; rr=np.linalg.norm(p,axis=1); sel=(rr>=max(dot['diameter']/2+2,5))&(rr<=32)
   if sel.sum()<4:continue
   theta=np.arctan2(p[sel,1],p[sel,0]); sectors.update((np.floor((theta+np.pi)/(np.pi/4)).astype(int)%8).tolist());surrounding.append(a)
  if len(surrounding)>=2 and len(sectors)>=5:add('focal_surround',[dot]+surrounding,center=c.tolist(),angular_sectors=len(sectors))
 # Reflection about pair centroid bisector. Rotation allowed only to define axis, not to deform glyph.
 for a,b in itertools.combinations(arcs,2):
  if a['type'] not in ('curved','near_closed_curve') or b['type'] not in ('curved','near_closed_curve'):continue
  p,q=pp[a['id']],pp[b['id']]; x,y=p.mean(0),q.mean(0); d=np.linalg.norm(y-x); ratio=a['length']/b['length'];
  if not(8<=d<=65 and .65<=ratio<=1.55):continue
  u=unit(y-x); center=(x+y)/2; pr=p-2*((p-center)@u)[:,None]*u; dist=cdist(resample(pr),resample(q)); err=(dist.min(0).mean()+dist.min(1).mean())/2/max((a['length']+b['length'])/2,1)
  if err<=.095:add('mirrored_curve_pair',[a,b],center=center.tolist(),axis_direction=[float(-u[1]),float(u[0])],error=round(float(err),4))
  if comp[a['id']]!=comp[b['id']] and cdist(p,q).min()<=16 and min(a['length'],b['length'])>=12:add('fragmented_curve_pair',[a,b],ink_components=[comp[a['id']],comp[b['id']]])
 # Radial spokes around a detected enclosure or dot. Require actual outward radial orientation and distinct sectors.
 for anchor in dots+loops:
  c=centers[anchor['id']]; rays=[]; sectors=set()
  for a in arcs:
   p=pp[a['id']]-c; rr=np.linalg.norm(p,axis=1); near_i=rr.argmin();far_i=rr.argmax(); delta=rr[far_i]-rr[near_i];
   if delta<8 or delta/max(a['length'],1)<.60 or rr[near_i]>35 or rr[far_i]>65:continue
   v=p[far_i]; theta=np.arctan2(v[1],v[0]); sectors.add(int(np.floor((theta+np.pi)/(np.pi/4)))%8);rays.append(a)
  if len(sectors)>=3 and len(rays)>=3:add('radial_arrangement',[anchor]+rays,center=c.tolist(),angular_sectors=len(sectors))
 # Spiral candidate: winding about a candidate center with monotonically changing radius, not just curvature.
 for a in arcs:
  p=resample(pp[a['id']],40); candidates=[p.mean(0),p[0],p[-1]]+[centers[m['id']] for m in dots+loops]; best=None
  for c in candidates:
   q=p-c; rr=np.linalg.norm(q,axis=1); keep=rr>3; q=q[keep];rr=rr[keep]
   if len(rr)<25:continue
   ang=np.unwrap(np.arctan2(q[:,1],q[:,0])); winding=abs(ang[-1]-ang[0]); coherence=winding/max(np.abs(np.diff(ang)).sum(),1e-8); corr=abs(np.corrcoef(np.arange(len(rr)),rr)[0,1]); span=(rr.max()-rr.min())/max(rr.max(),1e-8)
   if winding>=3.5 and coherence>=.8 and corr>=.7 and span>=.35:
    score=winding*coherence*corr; candidate=(score,c,winding,coherence,corr)
    if best is None or score>best[0]:best=candidate
  if best is not None:add('spiral_candidate',[a],center=best[1].tolist(),winding_radians=round(float(best[2]),3),radial_trend=round(float(best[4]),3))
 # Triangular closed boundary, approximate polygon; open triangles deliberately not claimed.
 for l in loops:
  p=pp[l['id']]; span=np.linalg.norm(np.ptp(p,axis=0)); q=approximate_polygon(np.vstack([p,p[0]]),tolerance=span*.08)
  if len(q)>1 and np.linalg.norm(q[0]-q[-1])<1e-6:q=q[:-1]
  if len(q)==3:add('triangular_enclosure',[l],vertices=q.tolist())
 records[rid]={'name':r['name'],'source':r['source'],'svg':r['svg'],'conceptual_parents':r['conceptual_parents'],'observations':obs,'pair_templates':[{'type_pair':list(k),'members':m,'descriptor':z} for k,l in ds.items() for z,m in l]};descriptors[rid]={k:np.array([z for z,m in l]) for k,l in ds.items()}
 counts[rid]={k:sum(o['type']==k for o in obs) for k in ['enclosed_focal_point','focal_surround','mirrored_curve_pair','fragmented_curve_pair','radial_arrangement','spiral_candidate','triangular_enclosure']}
 features.append({'rune_id':rid,'name':r['name'],**counts[rid],'pair_templates':sum(map(len,ds.values()))})
# Compare type-matched relational pairs by symmetric nearest-neighbor distance; unmatched types penalized.
D=np.full((N,N),np.nan);np.fill_diagonal(D,0)
for i,j in itertools.combinations(range(N),2):
 a,b=descriptors[ids[i]],descriptors[ids[j]]; na=sum(map(len,a.values()));nb=sum(map(len,b.values()))
 if not na or not nb:continue
 va=vb=0.
 for k in a.keys()|b.keys():
  if k not in b:va+=len(a[k])*.5
  elif k not in a:vb+=len(b[k])*.5
  else:
   d=np.minimum(cdist(a[k],b[k])/np.sqrt(12),.5);va+=d.min(1).sum();vb+=d.min(0).sum()
 D[i,j]=D[j,i]=(va/na+vb/nb)/2
W=np.zeros((N,N));index={r:i for i,r in enumerate(ids)}
for r in csv.DictReader((B/'shape_distances.csv').open()):
 i,j=index[r['rune_a']],index[r['rune_b']];W[i,j]=W[j,i]=float(r['distance'])
# Full candidate set with unavailable compound comparisons ranked last, whole metric always available.
rankC=np.full((N,N),np.nan);rankW=np.full((N,N),np.nan);rankF=np.full((N,N),np.nan)
for i in range(N):
 k=np.arange(N)!=i;rankW[i,k]=rankdata(W[i,k],method='min');rankC[i,k]=rankdata(np.where(np.isfinite(D[i,k]),D[i,k],np.inf),method='min');
 # Equal rank fusion predeclared; if query has no relational evidence, use whole only.
 s=(rankC[i,k]+rankW[i,k])/2 if descriptors[ids[i]] else rankW[i,k];rankF[i,k]=rankdata(s,method='min')
local={(r['child'],r['parent']):int(r['rank']) for r in csv.DictReader((V/'parent_local_similarity.csv').open())}; edges=[]
for child,r in R.items():
 i=index[child]
 for parent in r['conceptual_parents']:
  j=index[parent]; cr=int(rankC[i,j]) if np.isfinite(D[i,j]) else None; wr=int(rankW[i,j]);fr=int(rankF[i,j]);lr=local.get((child,parent));
  status='corroborated top-10' if cr is not None and cr<=10 and wr<=10 else 'compound-only top-10; inspect' if cr is not None and cr<=10 else 'whole-only top-10; inspect' if wr<=10 else 'no top-10 corroboration'
  if cr is None:status='compound unavailable; whole-only fallback'
  edges.append(dict(child=child,child_name=names[child],parent=parent,parent_name=names[parent],compound_rank=cr,whole_rank=wr,local_rank=lr,fused_rank=fr,cross_check=status))
common=[e for e in edges if e['compound_rank'] is not None and e['local_rank'] is not None]; metrics={k:sum(e[k]<=10 for e in common) for k in ['compound_rank','whole_rank','local_rank','fused_rank']}; summary={'runes':N,'compound_observations':sum(sum(v.values()) for v in counts.values()),'counts_by_type':{k:sum(v[k] for v in counts.values()) for k in next(iter(counts.values()))},'runes_with_observation':sum(any(v.values()) for v in counts.values()),'pair_templates':sum(f['pair_templates'] for f in features),'runes_with_pairs':sum(bool(v) for v in descriptors.values()),'active_edges':len(edges),'common_edges':len(common),'top10':metrics,'both_top10':sum(e['compound_rank']<=10 and e['whole_rank']<=10 for e in common),'either_top10':sum(e['compound_rank']<=10 or e['whole_rank']<=10 for e in common),'random_expected':len(common)*10/(N-1),'unavailable_compound_edges':sum(e['compound_rank'] is None for e in edges),'top_examples':[e for e in edges if e['cross_check']=='corroborated top-10']}
save('compound_motifs.json',{'schema':'manaforger-compound-observations/1','runes':records});save('summary.json',summary);csvout('compound_features.csv',features);csvout('inheritance_crosscheck.csv',edges);csvout('compound_distances.csv',[{'rune_a':ids[i],'rune_b':ids[j],'compound_distance':round(float(D[i,j]),6) if np.isfinite(D[i,j]) else None,'whole_distance':W[i,j]} for i,j in itertools.combinations(range(N),2)]);print(json.dumps(summary,indent=2))
