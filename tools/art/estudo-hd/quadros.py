import sys, numpy as np; from t1 import *
# 0-3 parado S SE E N, 4 golpe S4, corrida e golpe para o gif
import motor; from clipes import clipes
id=sys.argv[1]; C=clipes(id); D={}; 
L=[('idle','S',0),('idle','SE',0),('idle','E',0),('idle','N',0),('attack1','S',4),('attack1','E',6)]; G=[(c,d,i) for c,d in (('run','S'),('run','E'),('attack1','S'),('attack1','E')) for i in range(len(C[c].tempos))]
M,_=monta(id)
for q in L+G: D['0|%s|%s|%d'%q]=hd.quadro(M,*q,2)
D['close']=hd.quadro(M,'idle','S',0,8,SS=3); D['close2']=hd.quadro(M,'idle','SE',0,8,SS=3); D['c2']=hd.quadro(M,'idle','S',0,2)
M,_=monta(id,'3c','3c')
for q in L: D['3c|%s|%s|%d'%q]=hd.quadro(M,*q,2)
for cj in ('0','3c'): Image.fromarray(D[cj+'|idle|S|0']).save(f'sp-2-{id[-1]}-{cj}.png')
D['tempos-run']=np.array(C['run'].tempos); D['tempos-attack1']=np.array(C['attack1'].tempos); np.savez(f'novo-{id}.npz',**D); print(id,len(D),C['run'].tempos,C['attack1'].tempos)
