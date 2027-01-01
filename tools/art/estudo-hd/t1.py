import sys; import hd, cara, veste, arsenal, time
import numpy as np; from PIL import Image
def motor_sk(id):
    import motor; return motor.Malha(id, [[cara.rosto(id)]]).sk
def monta(id, cj='0', w='1a'):
    ps = cara.cabeca(id) + (veste.corpo(id).padrao(None, 'tranca') if id == 'hero-f' else [])
    for l in ('torso', 'maos', 'pernas', 'pes'): ps += veste.pecas(id, f'{l}-{cj}')
    import heroi, estilo; c = heroi.CORES[id]; sk = motor_sk(id)
    if cj == '0': ps = cara.veste_nova(id, ps, c, sk); zw = sk.ombz - sk.bra - sk.ante; ps += [cara.mao(id, l, c, zw, sk.ombx, sk.omby) for l in (1, -1)]
    nm = [x for x in arsenal.nomes('espada') if x.endswith(w)][0];
    A = hd.Modelo.__new__(hd.Modelo); A.prep(id, arsenal.malha(id, 'espada', nm)); A.dono = 'espada'; return [hd.Modelo(id, ps), A], nm
if __name__ == '__main__':
    cj = sys.argv[2] if len(sys.argv) > 2 else '0'
    F = int(sys.argv[1]); L = [('idle','S',0),('idle','SE',0),('idle','E',0),('idle','N',0),('attack1','S',4)]; t = time.time(); rows = []
    for id in ('hero-m', 'hero-f'):
        M, _ = monta(id, cj, '1a' if cj == '0' else cj); f = []
        for c, d, i in L:
            o = hd.quadro(M, c, d, i, F); im = Image.new('RGBA', (96*F,)*2, (92,122,70,255)); im.alpha_composite(Image.fromarray(o)); f.append(np.asarray(im.convert('RGB'))[8*F:80*F, 18*F:78*F])
        rows.append(np.concatenate(f, 1)); print(id, time.time()-t)
    im = Image.fromarray(np.concatenate(rows)); z = 12 // F // 2; im.resize((im.width*z, im.height*z), 0).save(f't1-{F}-{cj}.png')
