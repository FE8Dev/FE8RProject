"""palprev.py <out.png> <anim> <frame names comma> <pal spec>...   pal spec: existing palette nid, or label=hex,hex,...(16)"""
import json,os,sys
os.environ['SDL_VIDEODRIVER']='dummy'
import pygame
pygame.init(); pygame.display.set_mode((1,1))
R=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'FE8R.ltproj', 'resources')
A={o['nid']:o for o in json.load(open(R+'/combat_anims/combat_anims.json',encoding='utf-8'))}
def load_pal(spec):
    if '=' in spec:
        label,h=spec.split('=')
        return label,[tuple(int(x[i:i+2],16) for i in (0,2,4)) for x in h.split(',')]
    d=json.load(open(R+'/combat_palettes/palette_data/'+spec+'.json'))[0][1]
    pal=[(0,0,0)]*16
    for (x,y),c in d: pal[y*8+x]=tuple(c)
    return spec,pal
def frame(anim,weapon,name,pal,scale=4,slots=None):
    w=[x for x in A[anim]['weapon_anims'] if x['nid']==weapon][0]
    f=[f for f in w['frames'] if f[0]==name][0]
    sheet=pygame.image.load(R+'/combat_anims/%s-%s.png'%(anim,weapon))
    x,y,ww,hh=f[1]
    s=pygame.Surface((ww,hh)); s.fill(pal[0])
    for i in range(ww):
        for j in range(hh):
            c=sheet.get_at((x+i,y+j)); idx=c[2]*8+c[1]
            if idx: s.set_at((i,j),pal[idx] if slots is None else ((255,0,255) if idx in slots else (60,60,60)))
    return pygame.transform.scale(s,(ww*scale,hh*scale))
if __name__=='__main__':
    out,anim,frames=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
    font=pygame.font.SysFont('consolas',14)
    rows=[]
    for spec in sys.argv[4:]:
        if spec.startswith('slots:'):
            for k in range(1,16):
                rows.append(('slot %d'%k,[frame(anim,'Sword',frames[0],[(128,160,128)]*16,3,{k})],None))
            continue
        label,pal=load_pal(spec)
        rows.append((label,[frame(anim,'Sword',f,pal) for f in frames],pal))
    if any(r[2] is None for r in rows):
        W=sum(r[1][0].get_width()+6 for r in rows[:8]); H=2*(rows[0][1][0].get_height()+22)
        img=pygame.Surface((W,H)); img.fill((30,30,30)); 
        for n,r in enumerate(rows):
            x=sum(q[1][0].get_width()+6 for q in rows[:n%8]); y=(n//8)*(r[1][0].get_height()+22)
            img.blit(font.render(r[0],True,(255,255,255)),(x,y)); img.blit(r[1][0],(x,y+18))
    else:
        W=max(sum(s.get_width()+6 for s in r[1]) for r in rows)+16*14+10; H=sum(max(s.get_height() for s in r[1])+24 for r in rows)
        img=pygame.Surface((W,H)); img.fill((30,30,30)); y=0
        for label,surfs,pal in rows:
            img.blit(font.render(label,True,(255,255,255)),(2,y)); x=0
            for s in surfs: img.blit(s,(x,y+18)); x+=s.get_width()+6
            for k,c in enumerate(pal): pygame.draw.rect(img,c,(x+k*14,y+18,13,26))
            y+=max(s.get_height() for s in surfs)+24
    pygame.image.save(img,out); print(out,img.get_size())
