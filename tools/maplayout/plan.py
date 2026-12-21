# 国ごとの拡大図に、ワールド座標の目盛りとマス（今の位置 or 案）を重ねて描く
# 使い方：python3 plan.py 国のキー(JP/TH/AZ/GB/BK) [layout.json] 出力.png
# layout.json を渡すと、その位置（ワールド座標）でマスを描く。渡さなければ index.html の今の位置
import sys, json, re
from PIL import Image, ImageDraw, ImageFont
import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mask import PANELS, REPO
key=sys.argv[1]; out=sys.argv[-1]; lay=json.load(open(sys.argv[2])) if len(sys.argv)>3 else None
px,py,pw,ph,img=PANELS[key]; S=1.6
im=Image.open(f'{REPO}/img/{img}.jpg').convert('RGB').resize((int(pw*S),int(ph*S)))
d=ImageDraw.Draw(im,'RGBA'); f=ImageFont.load_default()
for gx in range((px//50)*50, px+pw+1, 50):
    X=(gx-px)*S; d.line([(X,0),(X,im.height)],fill=(255,255,255,40)); d.text((X+2,2),str(gx),fill=(255,255,0,200),font=f)
for gy in range((py//50)*50, py+ph+1, 50):
    Y=(gy-py)*S; d.line([(0,Y),(im.width,Y)],fill=(255,255,255,40)); d.text((2,Y+2),str(gy),fill=(255,255,0,200),font=f)
# マス
src=open(f'{REPO}/index.html',encoding='utf8').read()
s=src.index('const MAP = ['); e=src.index('];',s)
MAP=json.loads('['+src[s+len('const MAP = ['):e]+']')
pos={m['no']:(m['x']*1.5+22, m['y']*1.5+78) for m in MAP}
if lay: pos.update({int(k):tuple(v) for k,v in lay.items()})
nos=sorted(pos)
pts=[]
for no in nos:
    X,Y=pos[no]; pts.append((no,(X-px)*S,(Y-py)*S))
for (a,x1,y1),(b,x2,y2) in zip(pts,pts[1:]):
    d.line([(x1,y1),(x2,y2)],fill=(255,80,80,200),width=3)
for no,X,Y in pts:
    if -60<X<im.width+60 and -60<Y<im.height+60:
        d.rectangle([X-33*S,Y-23*S,X+33*S,Y+23*S],outline=(255,255,255,230),width=2,fill=(30,80,200,120))
        d.text((X-10,Y-8),str(no),fill=(255,255,255,255),font=f)
im.save(out); print(im.size)
