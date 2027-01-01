# Vestuário: como desenhar uma peça

O herói é esculpido em 3D por campos de distância (`escultura.py`) e vira pixel art. Cada peça de armadura é um punhado de esculturas presas aos ossos dele; o movimento, a luz, os pixels e o encaixe com as outras peças saem sozinhos.

- `base.py`: `Corpo` (cx) traz medidas, superfícies do corpo (`tronco`, `braco`, `perna`, `pe`, `cranio`), onde prender (`no_tronco`, `no_braco`, `no_ombro`, `na_perna`, `no_pe`, `na_mao`, `na_cabeca`) e os panos (`pano`).
- `materiais.py`: cores por modelo e raridade, as mesmas dos itens da mochila.
- `torso.py`, `elmo.py`, `membros.py`: `PECAS = {lugar: f(cx, t, r) -> [peças]}`, t de 1 a 5, r de 0 (comum) a 3 (épico); `LENDARIOS = {id: f(cx) -> [peças]}`.
- `magia.py`: túnicas e chapéus de mago, modelos 6 a 10 do torso e do elmo.
- `veste.py prova x.png --so torso-3c --clipes idle:0,run:3,attack1:3`: folha para olhar. `--so "conjunto 3c"` veste tudo; `--tira` mostra o clipe inteiro; cada `--so` é uma linha.

Regras de quem desenha:

1. A folha de um lugar cobre o corpo inteiro daquele lugar. Nada por baixo aparece: o torso inclui braços até o punho, gola e saia ou saiote; as mãos incluem mãos e antebraço de baixo; as pernas vão do quadril ao tornozelo; os pés, da sola ao cano. Qualquer peça combina com qualquer outra, então não conte com a vizinha. Limites: o elmo não passa do queixo para baixo de z = 140; ombreiras sobem até z = 152 no máximo, para não tapar o rosto.
2. Um pixel do quadro tem cerca de 3 unidades. Detalhe menor que 3 some; orla precisa de 3 a 4 unidades, pedra de 5 ou mais, chifre de 3 na ponta. Poucas formas grandes e claras ganham de muitas pequenas.
3. Brilho acima de .6 vira metal (reflexo em faixas). Couro e pano ficam de .02 a .2.
4. Nome do material (`mat`): cada um vota separado no pixel. Nome que começa com `pele`, `rosto` ou `mao` usa a rampa de pele: só para pele. Nome com `olho` ganha peso triplo e não leva vinco: use para olhos e pedras que precisam aparecer.
5. Os dois heróis usam a mesma função: as medidas vêm de cx (k = .87 na heroína). Confira os dois.
6. Nada pode encostar na borda do quadro (`gera` avisa).

## Armas na mão

`arsenal.py` não esculpe arma por arma: lê as formas de `tools/itens` (o desenho da mochila) e dá volume a elas. `nomes(arma)` lista as folhas; `malha(herói, arma, nome)` devolve a peça pronta. Medidas e encaixe no punho ficam na função de cada tipo (`espada`, `martelo`, …). Grave com `veste.py gera --so arma-sword` ou `--so brasa-faminta`; `--so arma` faz todas (uns 6 minutos por herói). Se a saída disser "ENCOSTA NA BORDA", encurte a arma.
