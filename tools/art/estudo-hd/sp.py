import sys; from t1 import *
id=sys.argv[1]; cj=sys.argv[2]; M,_=monta(id,cj,'1a' if cj=='0' else cj)
for F in map(int,sys.argv[3].split(',')): Image.fromarray(hd.quadro(M,'idle','S',0,F,SS=max(3,10//F))).save(f'sp-{F}-{id[-1]}-{cj}.png')
