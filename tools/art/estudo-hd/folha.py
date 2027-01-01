import numpy as np; from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FN='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; ft=lambda s,b=1: ImageFont.truetype(FB if b else FN,s)
BG=(34,30,36); VE=(92,122,70); OU=(226,190,110); BR=(236,230,222)
A={h:np.load(f'atual-{h}.npz') for h in ('hero-m','hero-f')}; N={h:np.load(f'novo-{h}.npz') for h in ('hero-m','hero-f')}; e=np.load('../estudo/atual.npz'); print('atual confere:',(e['hero-m|viajante|0']==A['hero-m']['0|idle|S|0']).all())
def sp(a,k,cx,w=60,y0=11,h=63,z=6):
    n=a.shape[0]; F=n//96; im=Image.new('RGBA',(n,n),VE+(255,)); im.alpha_composite(Image.fromarray(a)); im=im.convert('RGB'); x0=int(round(cx-w/2)); t=Image.new('RGB',(w*F,h*F),VE); t.paste(im,(-x0*F,-y0*F)); return t.resize((w*z,h*z),0)
def cent(k,hs=('hero-m','hero-f')):
    c=[np.nonzero(A[h][k][...,3].any(0))[0] for h in hs]; return (min(q[0] for q in c)+max(q[-1] for q in c)+1)/2
W,Ht=1440,3420; S=Image.new('RGB',(W,Ht),BG); d=ImageDraw.Draw(S); y=0
def tit(t,alt=56,f=32):
    global y; d.text((W//2,y+alt//2),t,font=ft(f),fill=OU,anchor='mm'); y+=alt
def rot(x,yy,t): w=d.textlength(t,font=ft(26)); d.rectangle((x,yy,x+w+24,yy+40),fill=BG); d.text((x+12,yy+20),t,font=ft(26),fill=BR if t=='Atual' else OU,anchor='lm')
tit('O personagem de hoje, mais polido e em HD',74,40)
for s,cj in (('m','0'),('f','0')):
    for i,v in enumerate(('atual','2')):
        im=Image.open(f'cena-{s}-{cj}-{v}.png').convert('RGB').crop((815,395,1174,595)); S.paste(im.resize((718,400),0),(i*722,y)); rot(i*722,y,'Atual' if i==0 else 'Nova')
    y+=404
d.text((W//2,y+16),'No jogo, com o mapa e a Maeve de hoje',font=ft(24,0),fill=BR,anchor='mm'); y+=42
for h,t in (('hero-m','Herói: frente, lado, costas e golpe'),('hero-f','Heroína: frente, lado, costas e golpe')):
    tit(t,50); ks=('0|idle|S|0','0|idle|E|0','0|idle|N|0','0|attack1|S|4')
    for r in (0,1):
        for c in (0,1):
            k=ks[r*2+c]; yy=19 if 'attack' in k else 11; S.paste(sp(A[h][k],k,cent(k),y0=yy),(c*360-(c==1)*2,y)); S.paste(sp(N[h][k],k,cent(k),y0=yy),(722+c*360,y))
        if r==0: rot(0,y,'Atual'); rot(722,y,'Nova')
        y+=378
    y+=2
tit('Conjunto raro, com a espada',50)
for i,h in enumerate(('hero-m','hero-f')):
    k='3c|idle|S|0'; S.paste(sp(A[h][k],k,cent(k)),(i*360,y)); S.paste(sp(N[h][k],k,cent(k)),(722+i*360,y))
rot(0,y,'Atual'); rot(722,y,'Nova'); y+=380
tit('De perto',50)
for i,h in enumerate(('hero-m','hero-f')):
    for j,a in ((0,A[h]['0|idle|S|0']),(1,N[h]['0|idle|S|0'])): S.paste(sp(a,0,48.5,30,10,30,12),(j*722+i*360,y))
rot(0,y,'Atual'); rot(722,y,'Nova'); y+=360
S=S.crop((0,0,W,y)); S.save('amostra-hd.png',optimize=True); print(S.size)
# gif
from PIL import Image as I
def linha(F_): pass
T=[float(x) for x in N['hero-m']['tempos-attack1']]; fr=[]; du=[]
run=12; b=[np.nonzero(D[h][k][...,3]) for D,F in ((A,1),(N,2)) for h in D for k in D[h].files if k[:2]=='0|' and ('run' in k or 'attack' in k) for F in (F,)]; lim=[(q[0].min()/f,q[0].max()/f,q[1].min()/f,q[1].max()/f) for q,f in zip(b,[1]*0+[1 if i<len(b)//2 else 2 for i in range(len(b))])]; lim=np.array(lim); print('limites',lim[:,0].min(),lim[:,1].max(),lim[:,2].min(),lim[:,3].max()); GW,GY,GH=96,4,80; WW,HH=GW*16+4,52+GH*8+4
seq=[('run',i,50) for _ in range(3) for i in range(run)]
pa=[('attack1',i,max(20,int(round(((T[i+1]-T[i]) if i+1<12 else 120)*1.6/10))*10)) for i in range(12)]; seq+=(pa+[('idle',0,260)])*2
for c,i,ms in seq:
    im=Image.new('RGB',(WW,HH),BG); q=ImageDraw.Draw(im); q.text((WW//4,26),'Atual',font=ft(30),fill=BR,anchor='mm'); q.text((3*WW//4,26),'Nova',font=ft(30),fill=OU,anchor='mm')
    for r,h in enumerate(('hero-m','hero-f')):
        for l,D in enumerate((A,N)):
            for m,dr in enumerate(('S','E')): k=f'0|{c}|{dr}|{i}'; im.paste(sp(D[h][k],0,48,80,10,68,6).resize((237,201*1),1) if 0 else sp(D[h][k],0,48,80,6,68,6).resize((240,204),1) if 0 else sp(D[h][k],0,48,GW,GY,GH,4),(l*(GW*8+4)+m*GW*4,52+r*(GH*4+4)))
    fr.append(im); du.append(ms)
pal=fr[20].quantize(255,method=0,dither=0); amostra=Image.new('RGB',(WW,HH*3)); [amostra.paste(fr[i],(0,HH*j)) for j,i in enumerate((2,42,55))]; pal=amostra.quantize(255,dither=0)
g=[f.quantize(palette=pal,dither=0) for f in fr]; g[0].save('movimento-hd.gif',save_all=True,append_images=g[1:],duration=du,loop=0,optimize=False); fr[42].save('g1.png'); fr[3].save('g0.png')
