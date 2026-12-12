from pathlib import Path
import json,io,csv,math
import numpy as np
from scipy.ndimage import distance_transform_edt,label
from skimage.morphology import skeletonize
from skimage.measure import euler_number,find_contours,approximate_polygon
from PIL import Image
import cairosvg
from itertools import combinations
p=Path(__file__).resolve().parent; idx=json.load(open(p/'glyph_index.json')); rs=json.load(open(p/'registry_snapshot.json'))['runes']; by={r['rune_id']:r for r in rs}; names={r['rune_id']:r['canonical_name'] for r in rs}; ids=list(names)
S=160
masks={}; skels={}; metrics={}; dist={}; geometry={}
for o in idx:
 rid=o['rune_id']; im=Image.open(io.BytesIO(cairosvg.svg2png(url=str(p/o['svg']),output_width=S,output_height=S))).convert('RGBA'); mask=np.array(im)[:,:,3]>=128; sk=skeletonize(mask); masks[rid]=mask; skels[rid]=sk; dist[rid]=distance_transform_edt(~sk); ys,xs=np.where(mask); py,px=np.where(sk)
 # skeleton pixel graph; suppress redundant diagonals at right-angle junctions
 pixels=set(zip(py.tolist(),px.tolist())); adj={a:[] for a in pixels}
 for y,x in pixels:
  for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
   b=(y+dy,x+dx)
   if b not in pixels:continue
   if dy and dx and ((y+dy,x) in pixels or (y,x+dx) in pixels):continue
   a=(y,x);adj[a].append(b);adj[b].append(a)
 # segment at degree != 2; loops separately
 visited=set(); paths=[]; nodes={a for a,n in adj.items() if len(n)!=2}
 def edge(a,b):return tuple(sorted([a,b]))
 def walk(a,b):
  chain=[a,b];visited.add(edge(a,b)); prev,cur=a,b
  while cur not in nodes:
   nxt=next((q for q in adj[cur] if q!=prev and edge(cur,q) not in visited),None)
   if nxt is None:break
   visited.add(edge(cur,nxt));chain.append(nxt);prev,cur=cur,nxt
  return chain
 for a in sorted(nodes):
  for b in sorted(adj[a]):
   if edge(a,b) not in visited:paths.append(walk(a,b))
 for a in sorted(pixels):
  for b in sorted(adj[a]):
   if edge(a,b) not in visited:paths.append(walk(a,b))
 def coords(chain):
  arr=approximate_polygon(np.array(chain,float),tolerance=.8) if len(chain)>2 else np.array(chain,float)
  return [[round((x+.5)*100/S,3),round((y+.5)*100/S,3)] for y,x in arr]
 segs=[coords(c) for c in paths]; comps=label(mask,structure=np.ones((3,3)))[1]; holes=int(comps-euler_number(mask,connectivity=2)); junction_mask=np.zeros_like(mask)
 for (y,x),v in adj.items():
  if len(v)>2:junction_mask[y,x]=True
 junctions=label(junction_mask,structure=np.ones((3,3)))[1]
 # lengths from original skeleton graph
 length=sum(math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in visited)*100/S
 features={'ink_components':int(comps),'holes':holes,'aspect_ratio':round((xs.max()-xs.min()+1)/(ys.max()-ys.min()+1),4),'ink_area_fraction':round(mask.mean(),5),'skeleton_length':round(length,3),'skeleton_endpoints':sum(len(n)==1 for n in adj.values()),'skeleton_junction_clusters':int(junctions),'native_path_count':o['native_path_count'],'horizontal_reflection_iou':round((mask&mask[:,::-1]).sum()/(mask|mask[:,::-1]).sum(),4),'vertical_reflection_iou':round((mask&mask[::-1,:]).sum()/(mask|mask[::-1,:]).sum(),4)}
 metrics[rid]=features;geometry[rid]={'rune_id':rid,'coordinate_system':'normalized 100x100, x right y down','native_vector':o['svg'],'features':features,'approximate_centerline_polylines':segs,'isolated_centerline_points':[coords([a])[0] for a,n in sorted(adj.items()) if not n]}
# Whole-shape resemblance, orientation preserved, lower is closer. normalized distance relative to canvas
scores={}
for a,b in combinations(ids,2):
 scores[tuple(sorted((a,b)))]=round(float((dist[a][skels[b]].mean()+dist[b][skels[a]].mean())/2/S*100),4)
def score(a,b):return 0.0 if a==b else scores[tuple(sorted((a,b)))]
rows=[]; allpairs=[]
for r in rs:
 a=r['rune_id']; parents=r.get('parent_runes') or []; parents=[b for b in parents if b in names and b!=a]; nearest=sorted((score(a,b),b) for b in ids if b!=a)
 for b in set(parents):
  rank=1+sum(v<score(a,b) for v,c in nearest); rows.append({'child':a,'child_name':names[a],'parent':b,'parent_name':names[b],'distance':score(a,b),'rank_of_110':rank,'top_10':rank<=10});
 geometry[a]['nearest_whole_shape']=[{'rune_id':b,'name':names[b],'distance':v} for v,b in nearest[:8]]
 geometry[a]['conceptual_parents']=[{'rune_id':b,'name':names[b],'distance':score(a,b),'rank_of_110':1+sum(v<score(a,b) for v,c in nearest)} for b in parents]
for (a,b),s in scores.items():allpairs.append({'rune_a':a,'rune_b':b,'distance':s})
for path,items in [('parent_similarity.csv',rows),('shape_distances.csv',allpairs),('geometry_features.csv',[{'rune_id':a,'name':names[a],**metrics[a]} for a in ids])]:
 with open(p/path,'w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
(p/'geometry.json').write_text(json.dumps({'method':'160px native SVG rasterization; threshold alpha >= 128; skeletonization; normalized symmetric mean nearest-centerline distance; not stroke-order recovery','runes':geometry},indent=2))
summary={'runes':len(ids),'pair_count':len(scores),'parent_edges_tested':len(rows),'parent_top10_count':sum(x['top_10'] for x in rows),'parent_mean_distance':float(np.mean([x['distance'] for x in rows])),'all_pair_mean_distance':float(np.mean(list(scores.values()))),'top10_random_expectation_fraction':10/110,'top10_parent_fraction':sum(x['top_10'] for x in rows)/len(rows),'closest_parent_edges':sorted(rows,key=lambda x:x['distance'])[:15]}
(p/'analysis_summary.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
