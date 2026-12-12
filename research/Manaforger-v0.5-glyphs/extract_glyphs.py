import fitz,json,math,os,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import cairosvg,io
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data/Manaforger-v0.4-reviewed')
source=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/mnt/data/Class.pdf')
out=Path(__file__).resolve().parent
rs=json.load(open(base/'runes.json'))['runes']; doc=fitz.open(source); pages=[p.get_drawings() for p in doc[:5]]
# native PDF path bounds, selected by center in a rune region; adjustments stored separately
adj=json.load(open(out/'selection_overrides.json')) if (out/'selection_overrides.json').exists() else {}
def num(x): return f'{x:.5f}'.rstrip('0').rstrip('.') or '0'
def pt(p):return f'{num(p.x)} {num(p.y)}'
def pathdata(d):
 s=[]; last=None
 for item in d['items']:
  t=item[0]
  if t in ('l','c'):
   a=item[1]; z=item[-1]
   if last is None or abs(last.x-a.x)>1e-5 or abs(last.y-a.y)>1e-5:
    if last is not None and d['type']!='s':s.append('Z')
    s.append('M '+pt(a))
   s.append(('L '+pt(z)) if t=='l' else ('C '+' '.join(pt(x) for x in item[2:])))
   last=z
  elif t=='re':
   b=item[1]; s.append(f'M {num(b.x0)} {num(b.y0)} H {num(b.x1)} V {num(b.y1)} H {num(b.x0)} Z'); last=None
  elif t=='qu':
   q=item[1]; s.append('M '+pt(q.ul)+' L '+pt(q.ur)+' L '+pt(q.lr)+' L '+pt(q.ll)+' Z');last=None
  else: raise ValueError(item)
 if d.get('closePath') or d['type']!='s': s.append('Z')
 return ' '.join(s)
def pathsvg(d):
 f='black' if 'f' in d['type'] else 'none'; s='black' if 's' in d['type'] else 'none'; width=d.get('width') or 0
 cap=['butt','round','square'][int(max(d.get('lineCap') or [0]))]; join=['miter','round','bevel'][int(d.get('lineJoin') or 0)]
 return f'<path d="{pathdata(d)}" fill="{f}" stroke="{s}" stroke-width="{num(width)}" stroke-linecap="{cap}" stroke-linejoin="{join}" fill-rule="'+('evenodd' if d.get('even_odd') else 'nonzero')+'"/>'
(out/'svg').mkdir(exist_ok=True); (out/'originals').mkdir(exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
canvas=Image.new('RGB',(900,math.ceil(len(rs)/9)*106),'white'); draw=ImageDraw.Draw(canvas); index=[]
for i,r in enumerate(rs):
 rid=r['rune_id']; p=r['glyph_crop_reference']['page']; x,y=[a*.5625 for a in r['glyph_crop_reference']['center_1088x1408']]; im=Image.open(base/r['glyph']).convert('RGB'); w,h=im.size
 b=[x-w*.5625/2,y-h*.5625/2,x+w*.5625/2,y+h*.5625/2]; o=adj.get(rid,{})
 if 'box' in o:b=o['box']
 chosen=[]
 for d in pages[p-1]:
  q=d['rect']; cx=(q.x0+q.x1)/2;cy=(q.y0+q.y1)/2
  if ((b[0]<=cx<=b[2] and b[1]<=cy<=b[3]) and d['seqno'] not in o.get('exclude',[])) or d['seqno'] in o.get('include',[]): chosen.append(d)
 if 'only' in o:chosen=[d for d in pages[p-1] if d['seqno'] in o['only']]
 if not chosen:print('EMPTY',rid);continue
 bb=fitz.Rect(chosen[0]['rect']);
 for d in chosen:bb|=d['rect']
 pad=max([(d.get('width') or 0) for d in chosen])/2+.3;bb=fitz.Rect(bb.x0-pad,bb.y0-pad,bb.x1+pad,bb.y1+pad)
 scale=80/max(bb.width,bb.height); tx=50-scale*(bb.x0+bb.x1)/2;ty=50-scale*(bb.y0+bb.y1)/2
 body='\n'.join(pathsvg(d) for d in chosen)
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><title>{r["canonical_name"]}</title><g transform="translate({num(tx)} {num(ty)}) scale({num(scale)})">{body}</g></svg>'
 (out/'svg'/f'{rid}.svg').write_text(svg); im.save(out/'originals'/f'{rid}.png')
 pic=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=78,output_height=78))).convert('RGBA'); col=i%9;row=i//9; canvas.paste(pic,(col*100+11,row*106),pic);draw.text((col*100+4,row*106+77),rid+' '+r['canonical_name'][:9],font=font,fill='black')
 index.append({'rune_id':rid,'name':r['canonical_name'],'svg':f'svg/{rid}.svg','original':f'originals/{rid}.png','source':{'document':'Class.pdf','page':p,'pdf_selection_box':b,'pdf_path_seqnos':[d['seqno'] for d in chosen]},'native_path_count':len(chosen),'pdf_ink_bounds':list(bb),'normalization':{'scale':scale,'translate':[tx,ty]},'status':'native vector extraction; provisional pending glyph review'})
canvas.save(out/'glyph_gallery.png');(out/'glyph_index.json').write_text(json.dumps(index,indent=2))
