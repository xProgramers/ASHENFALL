# zoom da cabeça em alta definição para julgar a forma
import sys; from t1 import *
F=int(sys.argv[1]); L=[('idle','S',0),('idle','SE',0),('idle','E',0),('idle','N',0),('idle','NE',0)]; rows=[]
for id in ('hero-m','hero-f'):
    M,_=monta(id); f=[]
    for c,d,i in L:
        o=hd.quadro(M,c,d,i,F,SS=max(2,10//F)); im=Image.new('RGBA',(96*F,)*2,(92,122,70,255)); im.alpha_composite(Image.fromarray(o)); f.append(np.asarray(im.convert('RGB').crop((32*F,12*F,64*F,46*F)).resize((380,404),0 if F<4 else 1)))
    rows.append(np.concatenate(f,1))
Image.fromarray(np.concatenate(rows)).save(f't2-{F}.png')
