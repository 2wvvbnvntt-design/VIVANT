# 国ごとに、流れがわかりやすい形（行ったり来たり・U字）でマスの位置を探して layout.json に書き出す
# マスが国の上に乗っていること（96%以上）、拡大図の枠と国名の札にかからないことを条件に、マスの間隔が広い並びを選ぶ
# 日本は今の並び（2マスずつ上下するジグザグ）のままにしてあるので、ここでは扱わない
import sys, json, itertools, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mask import *
M={k:mask(k) for k in PANELS}
NAME={'JP':'日本','TH':'タイ','AZ':'アゼルバイジャン','GB':'ゴルバド共和国','BK':'バルカ共和国'}
def ok_panel(k,x,y,mg=12):
    px,py,pw,ph,_=PANELS[k]
    if not (px+mg<=x-33 and x+33<=px+pw-mg and py+mg<=y-23 and y+23<=py+ph-mg): return False
    # 左上の国名の札に重ならない
    lx0,ly0=px+12,py+12; lx1=lx0+len(NAME[k])*23+62; ly1=ly0+36
    if x+33>lx0-6 and x-33<lx1+6 and y+23>ly0-6 and y-23<ly1+6: return False
    return True
def fr(a,b,s):
    v=a
    while v<=b+1e-9: yield v; v+=s
def best(k, gen, params, score, need=0.96):
    bv=None
    for p in itertools.product(*params):
        pos=gen(*p)
        if not all(ok_panel(k,x,y) for x,y in pos.values()): continue
        cs=[coverage(k,x,y,M[k]) for x,y in pos.values()]
        if min(cs)<need: continue
        sc=score(pos,*p)+min(cs)*20
        if bv is None or sc>bv[0]: bv=(sc,p,pos,min(cs))
    return bv
def serp(start, x0,y0,dx,dy, rows):
    """rows: [(行の番号, [列…])] を順に並べる"""
    pos={}; n=start
    for r,cols in rows:
        for c in cols: pos[n]=(x0+c*dx, y0+r*dy); n+=1
    return pos
res={}
# アゼルバイジャン：右上から入る → 3段の行ったり来たり → 左下から出る
b=best('AZ', lambda x0,y0,dx,dy: (lambda p:(p.update({20:(p[20][0]+12,p[20][1])}) or p))(serp(20,x0,y0,dx,dy,[(0,[3,2,1,0]),(1,[0,1,2,3]),(2,[3,2,1,0])])),
       [fr(200,320,4),fr(80,180,4),fr(88,104,4),fr(64,78,2)], lambda pos,x0,y0,dx,dy: dx+dy*1.5)
print('AZ',b[1],round(b[3],3)); res.update(b[2])
# バルカ共和国：左下から入る → 3段の行ったり来たり → 右上から出る
b=best('BK', lambda x0,y0,dx,dy: serp(47,x0,y0,dx,dy,[(2,[0,1,2,3]),(1,[3,2,1,0]),(0,[0,1,2,3])]),
       [fr(820,1080,5),fr(60,220,4),fr(96,130,4),fr(66,80,2)], lambda pos,x0,y0,dx,dy: dx*0.5+dy*1.5)
print('BK',b[1],round(b[3],3)); res.update(b[2])
# タイ：右下から入る → 3段の行ったり来たり（下の段から）→ 上の段の左の空港から出る
b=best('TH', lambda x0,y0,dx,dy: serp(9,x0,y0,dx,dy,[(2,[3,2,1,0]),(1,[0,1,2,3]),(0,[3,2,1])]),
       [fr(920,1060,4),fr(560,700,4),fr(84,104,4),fr(66,80,2)], lambda pos,x0,y0,dx,dy: dx+dy*1.5)
print('TH',b and (b[1],round(b[3],3)));
if b: res.update(b[2])
# ゴルバド共和国：左上から入る → 左を下りて、下を右へ、右を上って右上の空港へ
def gb(xl,yt,dyv,dxh):
    pos={}; n=32
    for k in range(5): pos[n]=(xl, yt+k*dyv); n+=1
    yb=yt+4*dyv
    for k in range(1,5): pos[n]=(xl+k*dxh, yb); n+=1
    xr=xl+5*dxh; pos[n]=(xr,yb); n+=1
    for k in range(1,6): pos[n]=(xr, yb-k*dyv); n+=1
    return pos
b=best('GB', gb, [fr(140,260,5),fr(520,660,5),fr(68,86,2),fr(84,112,4)], lambda pos,xl,yt,dyv,dxh: dxh+dyv*1.5)
print('GB',b[1],round(b[3],3)); res.update(b[2])
json.dump({str(k):[round(v[0],1),round(v[1],1)] for k,v in res.items()}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'layout.json'),'w'))
