# 国の範囲（拡大図でハイライトされた陸地。架空の国は斜線の範囲）を取り出して、マスがその上に乗っているかを調べる
# PANELS は index.html の PANELS と同じ値にしておくこと
from PIL import Image, ImageFilter
import numpy as np
import os
REPO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
PANELS={'JP':(1591,-12,550,555,'map_jp'),'TH':(898,457,502,533,'map_th'),'AZ':(101,-70,607,434,'map_az'),
        'GB':(-21,387,846,665,'map_gb'),'BK':(716,-39,836,418,'map_bk')}
FICT={'GB','BK'}
def mask(key):
    px,py,pw,ph,f=PANELS[key]
    im=np.asarray(Image.open(f'{REPO}/img/{f}.jpg').convert('RGB')).astype(int)
    R,G,B=im[...,0],im[...,1],im[...,2]
    if key in FICT: m=(R>=34)&(R<=130)&(G<=70)&(B<=110)&(R>G-6)
    else: m=(B>=95)&(B<=150)&(G>=45)&(G<=75)&(R<=60)
    # 1ワールド単位＝2.5px。ワールド座標の格子（1単位ごと）に縮めて、近くの割合でならす
    mi=Image.fromarray((m*255).astype(np.uint8)).resize((pw,ph),Image.BOX)
    if key in FICT: mi=mi.filter(ImageFilter.BoxBlur(6))
    return np.asarray(mi).astype(float)/255, px, py
def coverage(key, x, y, M=None, w=66, h=46):
    m,px,py=M or mask(key)
    x0=int(round(x-w/2-px)); y0=int(round(y-h/2-py))
    sub=m[max(0,y0):y0+h, max(0,x0):x0+w]
    if sub.size==0: return 0
    thr=0.35 if key in FICT else 0.5
    return float((sub>=thr).sum())/(w*h)
