# ドラム・F・規律の遵守の【キープ】を【永続】に直す（v2/img だけ）
# 使い方: python3 cards.py（../../img の元の画像から作り直す。Pillow・numpy と Noto Serif CJK JP が必要）
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import numpy as np, subprocess
HERE=Path(__file__).resolve().parent; SRC=str(HERE/'../../img')+'/'; OUT=str(HERE/'../img')+'/'
FONT=subprocess.run(['fc-match','-f','%{file}|%{index}','Noto Serif CJK JP:weight=210'],capture_output=True,text=True).stdout.split('|')
K=4
for c,(x0,y0,x1,y1),(tx,cy,size) in (('C02',(34,424,196,472),(26,448,41)),('C18',(34,424,196,472),(26,448,41)),('C24',(34,444,190,492),(26,468,40))):
    im=Image.open(SRC+c+'.jpg').convert('RGB'); a=np.asarray(im).astype(int)
    reg=a[y0:y1,x0:x1]; lum=reg.sum(2)
    ink=tuple(int(v) for v in np.median(reg[lum<np.percentile(lum,6)],axis=0)); print(c,'ink',ink)
    ys,xs=np.where(lum<360); print(' text box',x0+xs.min(),y0+ys.min(),x0+xs.max(),y0+ys.max())
    # 文字の下の紙の色で消す（すぐ右どなりの、何も書かれていない紙をコピー）
    patch=im.crop((x1+6,y0,x1+6+(x1-x0),y1)); im.paste(patch,(x0,y0))
    L=Image.new('L',(im.width*K,im.height*K),0); d=ImageDraw.Draw(L); f=ImageFont.truetype(FONT[0],size*K,index=int(FONT[1] or 0))
    bx=d.textbbox((0,0),'【永続】',font=f); h=bx[3]-bx[1]
    bl=d.textbbox((0,0),'【',font=f)
    left=x0+xs.min()                                  # 元の【の左はしにそろえる
    d.text((200,200),'【永続】',font=f,fill=255,stroke_width=int(K*0.35),stroke_fill=255); ib=L.getbbox(); g=L.crop(ib); L.paste(0,(0,0,L.width,L.height))
    L.paste(g,(left*K, int(cy*K-g.height/2)))
    L=L.resize(im.size,Image.LANCZOS)
    im=Image.composite(Image.new('RGB',im.size,ink),im,L); im.save(OUT+c+'.jpg',quality=93,subsampling=0)
