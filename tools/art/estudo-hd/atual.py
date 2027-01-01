import os,sys; os.environ['ESTILO']='atual'
R='/tmp/claude-0/s/292001112565/scratchpad/hd/tools/art'; sys.path.insert(0,R+'/roupa'); sys.path.insert(0,R)
import numpy as np, motor, veste, arsenal
from clipes import clipes
id=sys.argv[1]; C=clipes(id); L=[('idle','S',0),('idle','SE',0),('idle','E',0),('idle','N',0),('attack1','S',4),('attack1','E',6)]; G=[(c,d,i) for c,d in (('run','S'),('run','E'),('attack1','S'),('attack1','E')) for i in range(len(C[c].tempos))]
mov=motor.movimento(id); D={}
for cj,w in (('0','1a'),('3c','3c')):
    Q=L+(G if cj=='0' else []); b=[motor.desenha(veste.malha(id,m),Q,mov=mov) for m in ('cabeca','elmo-0',*(f'{l}-{cj}' for l in ('torso','maos','pernas','pes')))]
    ws=[x for x in arsenal.nomes('espada') if x.endswith(w)][0]; b.append(motor.desenha(arsenal.malha(id,'espada',ws),Q,arma='espada',mov=mov))
    for k,q in enumerate(Q): D[cj+'|%s|%s|%d'%q]=veste.junta([x[k] for x in b])[0]
np.savez(f'atual-{id}.npz',**D); print('atual',id,len(D))
