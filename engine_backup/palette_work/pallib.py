"""Palette preview helpers. study <anim>... -> study_<anim>.png ; sheet <unit> -> final_<unit>_N.png from palettes.json"""
import json,os,sys
os.environ['SDL_VIDEODRIVER']='dummy'
import pygame
pygame.init(); pygame.display.set_mode((1,1))
HERE=os.path.dirname(os.path.abspath(__file__))
R=os.path.join(HERE,'..','..','FE8R.ltproj','resources')
A={o['nid']:o for o in json.load(open(R+'/combat_anims/combat_anims.json',encoding='utf-8'))}
FONT=pygame.font.SysFont('consolas',13)
_sheets={}
def weapon(anim):
    for w in A[anim]['weapon_anims']:
        if os.path.exists(R+'/combat_anims/%s-%s.png'%(anim,w['nid'])) and w['frames']: return w
def pose_frames(w):
    poses={p[0]:[c[1][1] for c in p[1] if c[0]=='frame' and len(c[1])>1] for p in w['poses']}
    stand=(poses.get('Stand') or poses.get('Attack') or [w['frames'][0][0]])[0]
    att=poses.get('Attack') or [stand]
    return stand, att[min(len(att)-1,len(att)//2)]
def existing(nid):
    d=json.load(open(R+'/combat_palettes/palette_data/'+nid+'.json'))[0][1]
    pal=[None]*64
    for (x,y),c in d: pal[y*8+x]=tuple(c)
    return pal
def rgb(x): return tuple(int(x[i:i+2],16) for i in (0,2,4))
def resolve(anim,h):
    """a palettes.json entry -> 64 colours: a list of hex, or {"base": palette nid, "set": {slot: hex}}"""
    if isinstance(h,list): return [rgb(x) for x in h]+[None]*(64-len(h))
    pal=list(existing(h.get('base') or generic(anim)))
    for k,v in h['set'].items(): pal[int(k)]=rgb(v)
    return pal
def frame(anim,w,name,pal,scale=3,only=None):
    key=(anim,w['nid'])
    if key not in _sheets: _sheets[key]=pygame.image.load(R+'/combat_anims/%s-%s.png'%key)
    sheet=_sheets[key]; f=[f for f in w['frames'] if f[0]==name][0]; x,y,ww,hh=f[1]
    s=pygame.Surface((ww,hh)); s.fill((128,160,128))
    for i in range(ww):
        for j in range(hh):
            c=sheet.get_at((x+i,y+j)); idx=c[2]*8+c[1]
            if idx: s.set_at((i,j),((255,0,255) if idx==only else (60,60,60)) if only else (pal[idx] or (255,0,255)))
    return pygame.transform.scale(s,(ww*scale,hh*scale))
def generic(anim):
    names=[p[0] for p in A[anim]['palettes']]
    return A[anim]['palettes'][names.index('GenericBlue') if 'GenericBlue' in names else 0][1]
def row(label,anim,pal,scale=3):
    w=weapon(anim); st,at=pose_frames(w)
    a,b=frame(anim,w,st,pal,scale),frame(anim,w,at,pal,scale)
    shown=[(k,c) for k,c in enumerate(pal) if c]
    W=a.get_width()+b.get_width()+8+len(shown)*15; H=max(a.get_height(),b.get_height(),40)+18
    s=pygame.Surface((W,H)); s.fill((30,30,30)); s.blit(FONT.render(label,True,(255,255,255)),(2,1))
    s.blit(a,(0,18)); s.blit(b,(a.get_width()+4,18)); x=a.get_width()+b.get_width()+8
    for n,(k,c) in enumerate(shown):
        pygame.draw.rect(s,c,(x+n*15,18,14,22)); s.blit(FONT.render('%d'%k,True,(255,255,255)),(x+n*15,42))
    return s
def stack(rows,cols=1):
    per=(len(rows)+cols-1)//cols; colsurf=[]
    for c in range(cols):
        rs=rows[c*per:(c+1)*per]
        if not rs: continue
        s=pygame.Surface((max(r.get_width() for r in rs),sum(r.get_height()+4 for r in rs))); s.fill((30,30,30)); y=0
        for r in rs: s.blit(r,(0,y)); y+=r.get_height()+4
        colsurf.append(s)
    out=pygame.Surface((sum(s.get_width()+10 for s in colsurf),max(s.get_height() for s in colsurf))); out.fill((30,30,30)); x=0
    for s in colsurf: out.blit(s,(x,0)); x+=s.get_width()+10
    return out
def study(anim):
    w=weapon(anim); st,at=pose_frames(w); pals=A[anim]['palettes']
    rows=[row('%s  [%s]  generic=%s'%(anim,w['nid'],generic(anim)),anim,existing(generic(anim)),2)]
    others=[p for p in pals if not p[0].startswith('Generic') and p[1]!=generic(anim)][:1]
    for name,nid in others: rows.append(row('%s -> %s'%(name,nid),anim,existing(nid),2))
    used=sorted({i for i,c in enumerate(existing(generic(anim))) if c and i})
    cells=[frame(anim,w,st,None,1 if w['frames'][0][1][2]>70 else 2,only=k) for k in used]
    cw,ch=cells[0].get_size(); per=8
    g=pygame.Surface((per*(cw+4),((len(cells)+per-1)//per)*(ch+16))); g.fill((30,30,30))
    for n,(k,c) in enumerate(zip(used,cells)):
        x,y=(n%per)*(cw+4),(n//per)*(ch+16); g.blit(FONT.render(str(k),True,(255,255,255)),(x,y)); g.blit(c,(x,y+14))
    rows.append(g)
    return stack(rows)
if __name__=='__main__':
    if sys.argv[1]=='study':
        for anim in sys.argv[2:]:
            pygame.image.save(study(anim),os.path.join(HERE,'study','%s.png'%anim)); print(anim,' '.join('%d:%02x%02x%02x'%(i,*c) for i,c in enumerate(existing(generic(anim))) if c))
    else:
        unit=sys.argv[2]; spec=json.load(open(os.path.join(HERE,'palettes.json')))[unit]
        rows=[row('%s  -  %s'%(unit,anim),anim,resolve(anim,h),2) for anim,h in spec.items()]
        n=int(sys.argv[3]) if len(sys.argv)>3 else 7
        for i in range(0,len(rows),n):
            p=os.path.join(HERE,'final_%s_%d.png'%(unit,i//n+1)); s=stack(rows[i:i+n],2 if n>4 else 1); pygame.image.save(s,p); print(p,s.get_size())
