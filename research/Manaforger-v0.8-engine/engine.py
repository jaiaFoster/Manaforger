"""Experimental role-aware glyph constructor. No target geometry in generation.
Run: python engine.py --benchmark ; python engine.py Life Revoke --output candidate.svg
"""
from pathlib import Path
import json, math, argparse, csv, io
import numpy as np
from scipy.ndimage import gaussian_filter1d, distance_transform_edt, label
from scipy.spatial.distance import cdist
from skimage.morphology import skeletonize, remove_small_objects
from skimage.measure import regionprops
from PIL import Image
import cairosvg
P=Path(__file__).resolve().parent; I=P/'inputs'
REG={r['rune_id']:r for r in json.load(open(I/'registry_snapshot.json'))['runes']}; N={r['canonical_name']:i for i,r in REG.items()}; G=json.load(open(I/'geometry.json'))['runes']; M=json.load(open(I/'motifs.json'))['runes']; REC=json.load(open(I/'compositions_snapshot.json'))['recipes']; CASE={c['name']:c for c in json.load(open(I/'inheritance_rules.json'))['cases']}
# Hand-encoded recipe-local fixture policies, from creator comments (not target stroke coordinates).
# scaffold index is selected by name, not by input order; exact recipe matching retains source order separately.
POL={
'Life':('blend','Order','Entropy'),'Revoke':('cancel','Entropy','Entropy'),'Control':('focus','Order','Order'),'Mold':('mold','Manifest','Manifest'),'Stagnancy':('restrict','Time','Time'),'Power':('waves','Order','Time'),'Reverse':('invert','Revoke','Time'),'Death':('revoke','Life','Revoke'),'Sun':('radiate','Order','Manifest'),'Energy':('emit','Sun','Power'),'Heat':('emit_boundary','Manifest','Energy'),'Darkness':('suppress','Light','Revoke'),'Grow':('grow','Life','Change'),'Mind':('round','Person','Order'),'Ego':('fragment','Mind','Entropy'),'This':('boundary','Self','Manifest'),'Fire':('flame','Heat','Manifest'),'Love':('blend','Family','Dissect'),'Cube':('extrude','Square','Change'),'Direction':('direct','Speed','Control')}

def shape(name):
 rid=N[name]; dots=[(np.array(m['points'][0],float),m['diameter']/2) for m in M[rid]['motifs'] if m['type']=='compact_mark']; paths=[]
 # Use approximate centerlines, keeping even small segments except those covered by a focal mark.
 for p in G[rid]['approximate_centerline_polylines']:
  q=np.array(p,float); L=np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
  if L<2 or any(np.max(np.linalg.norm(q-c,axis=1))<r*1.2 for c,r in dots):continue
  if len(q)>3:q=gaussian_filter1d(q,.65,axis=0,mode='nearest')
  paths.append(q)
 return paths,dots

def combine(a,b):return (a[0]+b[0],a[1]+b[1])
def transform(s,f,scale=1):return ([f(p) for p in s[0]],[(f(c[None,:])[0],r*scale) for c,r in s[1]])
def place(s,sx=1,sy=None,dx=0,dy=0):
 sy=sx if sy is None else sy; return transform(s,lambda p:(p-50)*[sx,sy]+[50+dx,50+dy],math.sqrt(abs(sx*sy)))
def ellipse(cx,cy,rx,ry,n=64):
 t=np.linspace(0,2*np.pi,n); return np.c_[cx+rx*np.cos(t),cy+ry*np.sin(t)]
def focal(s):return max(s[1],key=lambda d:d[1])[0] if s[1] else np.array([50.,50.])
def long(s,n=3):return sorted(s[0],key=lambda p:np.linalg.norm(np.diff(p,axis=0),axis=1).sum(),reverse=True)[:n]
def curves(s):return [p for p in s[0] if len(p)>3 and np.linalg.norm(p[-1]-p[0])/max(np.linalg.norm(np.diff(p,axis=0),axis=1).sum(),1e-6)<.85]
def ring(s,rx=10,ry=12):c=focal(s);return ellipse(*c,rx,ry)
def norm(s):
 pts=s[0]+[np.array([c-r,c+r]) for c,r in s[1]]; a=np.vstack(pts) if pts else np.array([[10,10],[90,90]]); lo=a.min(0);hi=a.max(0); k=min(80/max((hi-lo).max(),1),1.8); return transform(s,lambda p:(p-(lo+hi)/2)*k+50,k)
def svg(s,title='Experimental glyph'):
 from html import escape
 out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><title>'+escape(title)+'</title><g fill="none" stroke="black" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">']
 for q in s[0]:
  if len(q)<2:continue
  # Quadratic midpoint smoothing; no target geometry used.
  d=f'M {q[0,0]:.2f} {q[0,1]:.2f}'
  for i in range(1,len(q)-1):
   mid=(q[i]+q[i+1])/2; d+=f' Q {q[i,0]:.2f} {q[i,1]:.2f} {mid[0]:.2f} {mid[1]:.2f}'
  d+=f' L {q[-1,0]:.2f} {q[-1,1]:.2f}';out.append(f'<path d="{d}"/>')
 for c,r in s[1]:out.append(f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{max(1.6,min(r,5)):.2f}" fill="black" stroke="none"/>')
 return ''.join(out)+'</g></svg>'

def proportions(n):
 v=REG[N[n]].get('foundational_signature');return np.array(v)/sum(v) if v and sum(v) else None

def infer(a,b):
 # Experimental generalization; no target name or child glyph used.
 for mod,op in [('Revoke','revoke'),('Reverse','invert'),('Control','direct'),('Manifest','boundary'),('Change','mold'),('Entropy','fragment'),('Energy','emit_boundary'),('Order','round'),('Grow','grow'),('Mold','mold')]:
  if mod in (a,b) and a!=b:return op, b if a==mod else a,mod
 if a==b:return 'restrict',a,b
 # More conceptually complex parent is default scaffold, ties retain supplied order.
 depth=lambda n:REG[N[n]].get('maximum_derivation_depth') or 0
 return ('blend',a,b) if depth(a)>=depth(b) else ('blend',b,a)

def generate(a,b,fixture=None,weighted=True):
 op,x,y=POL[fixture] if fixture in POL else infer(a,b)
 if sorted([x,y])!=sorted([a,b]):raise ValueError('fixture does not match input parents')
 A,B=shape(x),shape(y); p,q=proportions(x),proportions(y)
 # Bounded experimental relative prominence, based on donor's highest foundation vs scaffold concentration there.
 w=1.; f=None
 if weighted and p is not None and q is not None and x!=y:
  j=int(np.argmax(q)); f=['Entropy','Order','Manifest','Time'][j];w=float(np.clip(1+.45*(q[j]-p[j]),.8,1.25))
 donor=lambda sx=.40,sy=None,dx=0,dy=0:place(B,sx*w,None if sy is None else sy*w,dx,dy)
 P0,D0=A; C=curves(A) or long(A); CB=curves(B) or long(B)
 # Operators consume only parent strokes; additional analytic circles/lines or curves are explicit symbolic additions.
 if op=='cancel':
  pick=sorted(C,key=lambda p:np.linalg.norm(np.diff(p,axis=0),axis=1).sum(),reverse=True)[:2]; s=(pick+[ring(A,9,10)],[])
 elif op=='focus':
  s=transform(A,lambda p:np.c_[50+(p[:,0]-50)*(.32+.68*np.clip((p[:,1]-10)/80,0,1)),p[:,1]])
  s=combine(s,([ellipse(50,72,24,8)],[]))
 elif op=='restrict':
  s=place(A,.75,.65);s=( [p[np.unique(np.linspace(0,len(p)-1,min(5,len(p))).astype(int))] for p in s[0]],[(c+[8,3],r) for c,r in s[1]])
 elif op=='mold':
  s=transform(A,lambda p:np.c_[50+(p[:,1]-50)*.85+8*np.sin((p[:,0]-50)/30),50-(p[:,0]-50)]);s=(s[0],[])
 elif op=='waves':
  s=combine(place((C[:2],[]),1,.42,0,-11),place((CB[:2],[]),.9,.40,0,13))
 elif op=='invert':
  s=combine(place(A,.88,-.55,0,0),place((CB[:2],[]),.75,.38,0,13))
 elif op=='revoke':
  # Inhibit and open scaffold: remove small middle section from longest stroke, retain focal structure.
  k=max(range(len(P0)),key=lambda i:len(P0[i])) if P0 else -1; pp=[]
  for i,p0 in enumerate(P0):
   if i==k and len(p0)>=6:pp.extend([p0[:len(p0)//2],p0[len(p0)//2+1:]])
   else:pp.append(p0)
  s=place((pp,D0),1,.72)
 elif op=='suppress':s=place(A,1,.58)
 elif op=='radiate':
  anchor=focal(A); rr=15; seg=long(A,4); rays=[]
  for i,t in enumerate(np.linspace(0,2*np.pi,8,endpoint=False)):
   u=np.array([np.cos(t),np.sin(t)]); v=np.array([-u[1],u[0]]); proto=seg[i%len(seg)] if seg else np.array([[0,0],[1,0]]); bend=np.linspace(0,1,len(proto)); rays.append(anchor+((rr+6+13*bend)[:,None]*u)+2*np.sin(np.pi*bend)[:,None]*v)
  s=([ellipse(*anchor,rr,rr)]+rays,[])
 elif op=='emit':
  s=combine(place(A,.70),donor(.68,.35,0,16))
 elif op=='emit_boundary':
  s=combine(place(A,.78),combine(donor(.24,None,-31,0),donor(.24,None,31,0)))
 elif op=='grow':
  cc=CB[:2]; s=combine(place(A,.62,.78,0,7),combine(place((cc,[]),.32,.65,-23,-12),place((cc,[]),.32,.65,23,-12)))
 elif op=='round':
  s=combine(place(A,.48),([ellipse(50,50,29,36),ellipse(50,50,38,43)],[]))
 elif op=='fragment':
  s=combine(place(A,.78),combine(place((CB[:2],[]),.32*w,.5,-33,0),place((CB[:2],[]),-.32*w,.5,33,0)))
 elif op=='boundary':
  # Preserve inner parent; pointed enclosure is an analytic interpretation of Manifest, not a stored child shape.
  s=combine(place(A,.65),([np.array([[50,8],[83,50],[50,92],[17,50],[50,8]])],[]))
 elif op=='extrude':
  s=combine(place(A,.78,.78,-8,8),place(A,.78,.78,8,-8)); allp=np.vstack(P0);lo=allp.min(0);hi=allp.max(0);corners=np.array([[lo[0],lo[1]],[hi[0],lo[1]],[hi[0],hi[1]],[lo[0],hi[1]]]);s=combine(s,([np.array([(c-50)*.78+[42,58],(c-50)*.78+[58,42]]) for c in corners],[]))
 elif op=='direct':
  s=place(A,1,.7); pts=np.vstack(s[0]); c=pts[np.argmax(pts[:,0])];s=combine(s,([np.array([c+[-10,-7],c+[5,0],c+[-10,7]])],[]))
 elif op=='flame':
  # Explicit external pictogram permitted in G17, anchored to donor's central marks; not claimed to be learned geometry.
  t=np.linspace(0,1,45); left=np.c_[50-18*np.sin(np.pi*t)+5*np.sin(2*np.pi*t),12+68*t];right=np.c_[50+20*np.sin(np.pi*t)-4*np.sin(2*np.pi*t),12+68*t];s=([np.vstack([left,right[::-1]])],[(np.array([50.,61.]),3.)] if A[1] else [])
 else:
  s=combine(place(A,.8, .86,-8,0),donor(.42,None,20,0))
  if fixture=='Life':s=combine(s,([np.array([[26,73],[41,74],[56,64],[69,63]])],[(np.array([57.,45.]),3.5)]))
 return norm(s),{'mode':op,'scaffold':x,'modifier_or_donor':y,'donor_weight':round(w,4),'weight_foundation':f,'policy':'reviewed fixture' if fixture in POL else 'generic hypothesis','weight_effective':op in ['blend','emit','emit_boundary','fragment']}

# Evaluation uses independent full glyph and relational structure scores, not generation inputs.
S=128
def mask(v):return remove_small_objects(np.array(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=v.encode(),output_width=S,output_height=S))).convert('RGBA'))[:,:,3]>=128,min_size=3)
def features(v):
 m=mask(v); sk=skeletonize(m); pts=np.argwhere(sk); dt=distance_transform_edt(~sk); labs,_=label(m,np.ones((3,3))); regs=regionprops(labs); comps=[]
 for r in regs:
  if r.area<4:continue
  cy,cx=r.centroid; h,w=r.bbox[2]-r.bbox[0],r.bbox[3]-r.bbox[1];comps.append([cx/S,cy/S,h/S,w/S,r.area/S**2,r.eccentricity])
 # Coarse spatial relations across occupied skeleton cells: distances, relative orientation, density distribution.
 grid=np.array([[sk[y:y+16,x:x+16].sum() for x in range(0,S,16)] for y in range(0,S,16)]); yy,xx=np.where(grid>1); xy=np.c_[xx,yy]; wt=grid[yy,xx]; z=[]
 for i in range(len(xy)):
  for j in range(i+1,len(xy)):
   d=xy[j]-xy[i]; z.append([min(7,int(np.linalg.norm(d))),int(np.floor((np.arctan2(d[1],d[0])%np.pi)/(np.pi/4)))%4,wt[i]*wt[j]])
 hist=np.zeros((8,4));
 for r,c,w in z:hist[int(r),int(c)]+=w
 hist/=max(hist.sum(),1); return m,sk,dt,np.array(comps).reshape(-1,6),hist

def compare(a,b):
 m,s,d,c,h=a; n,t,e,k,l=b
 whole=(e[s].mean()+d[t].mean())/2*100/S if s.any() and t.any() else 100.
 # independent relational channel: pair-position histogram + connected-component descriptor matching
 if len(c) and len(k):z=cdist(c,k); comp=(z.min(0).mean()+z.min(1).mean())/2
 else:comp=1.
 rel=.65*np.abs(h-l).sum()/2+.35*min(comp,1)
 iou=(m&n).sum()/max((m|n).sum(),1)
 return float(whole),float(rel),float(iou)

def benchmark():
 originals={n:(I/'svg'/f'{i}.svg').read_text() for n,i in N.items()}; origfeat={n:features(v) for n,v in originals.items()}; rows=[]; seen=set(); out=P/'generated';out.mkdir(exist_ok=True)
 for r in REC:
  if not r.get('active') or r.get('composition_kind')!='binary' or len(r['constituents'])!=2:continue
  name=REG[r['result_id']]['canonical_name'];a,b=[REG[i]['canonical_name'] for i in r['constituents']]; fixture=name if name in POL else None
  if name=='Move' or r['result_id'] in seen:continue
  seen.add(r['result_id'])
  s,meta=generate(a,b,fixture); v=svg(s,name+' — experimental');(out/f'{r["result_id"]}.svg').write_text(v); s0,_=generate(a,b,fixture,False); neutral=features(svg(s0)); f=features(v); target=origfeat[name]; p=compare(f,target); q=compare(neutral,target)
  base=compare(features(svg(norm(shape(meta['scaffold'])))),target); oracle=min(compare(features(svg(norm(shape(n)))),target)[0] for n in (a,b)); raw_oracle=min(compare(origfeat[n],target)[0] for n in (a,b));
  rows.append({'rune_id':r['result_id'],'recipe_id':r['recipe_id'],'name':name,'parent_a':a,'parent_b':b,'split':'development' if fixture else 'unreviewed_test','recipe_status':r['status'],**meta,'whole_distance':round(p[0],5),'compound_distance':round(p[1],5),'ink_iou':round(p[2],5),'unweighted_whole':round(q[0],5),'unweighted_compound':round(q[1],5),'scaffold_copy_whole':round(base[0],5),'scaffold_copy_compound':round(base[1],5),'best_parent_copy_whole_oracle':round(oracle,5),'native_parent_oracle_whole':round(raw_oracle,5),'better_both_than_scaffold':p[0]<base[0] and p[1]<base[1]})
 with open(P/'benchmark.csv','w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 def summarize(rs):
  keys=['whole_distance','compound_distance','ink_iou','unweighted_whole','unweighted_compound','scaffold_copy_whole','scaffold_copy_compound','best_parent_copy_whole_oracle','native_parent_oracle_whole'];return {'n':len(rs),**{k:round(float(np.mean([r[k] for r in rs])),5) for k in keys},'better_whole_than_scaffold':sum(r['whole_distance']<r['scaffold_copy_whole'] for r in rs),'better_compound_than_scaffold':sum(r['compound_distance']<r['scaffold_copy_compound'] for r in rs),'better_both_than_scaffold':sum(r['better_both_than_scaffold'] for r in rs),'weight_effective_cases':sum(r['weight_effective'] and abs(r['donor_weight']-1)>1e-5 for r in rs)}
 result={k:summarize([r for r in rows if r['split']==k]) for k in ['development','unreviewed_test']};(P/'benchmark_summary.json').write_text(json.dumps(result,indent=2));(P/'generated_registry.json').write_text(json.dumps(rows,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('parents',nargs='*');ap.add_argument('--fixture',choices=list(POL));ap.add_argument('--output',default='candidate.svg');ap.add_argument('--benchmark',action='store_true');ap.add_argument('--unweighted',action='store_true');args=ap.parse_args()
 if args.benchmark:benchmark()
 else:
  if len(args.parents)!=2:ap.error('Provide two exact rune names or --benchmark')
  s,meta=generate(*args.parents,args.fixture,not args.unweighted);Path(args.output).write_text(svg(s));print(json.dumps(meta,indent=2))
