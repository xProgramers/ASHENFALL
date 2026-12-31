/** Mapas do jogo, na ordem do caminho. Cada um é um arquivo `assets/world/<id>.tmj`, carregado só quando se entra nele. `about` aparece na tela de carregamento. */
export const MAPS = {
  'greenfall-01': { name: 'Vale de Greenfall', levels: [1, 10], about: 'Pasto, riacho e as últimas casas de pé. Dizem que o vale era silencioso antes de os goblins descerem a serra.' },
  'greenfall-02': { name: 'Campos e Mata do Norte', levels: [7, 16], about: 'Trigo que ninguém colhe e uma mata que ninguém corta. Os lobos aprenderam a esperar.' },
  'greenfall-03': { name: 'Gruta da Nascente', levels: [10, 18], about: 'A água do vale nasce aqui embaixo. Alguma coisa nasce junto com ela.' },
  'greenfall-04': { name: 'Forte da Ordem da Brasa', levels: [14, 22], about: 'A Ordem jurou guardar o Santuário. Guardou tão bem que não deixou ninguém sair.' },
  'mourning-01': { name: 'Cais do Pranto', levels: [20, 30], about: 'Os barcos ainda chegam às quintas-feiras. Faz trinta anos que não trazem ninguém.' },
  'mourning-02': { name: 'Vila Submersa', levels: [25, 35], about: 'A água subiu numa noite só. O sino da igreja continua tocando a hora errada.' },
  'mourning-03': { name: 'Ninho da Viúva', levels: [28, 38], about: 'Onde a mata fecha, a teia começa. O que parece névoa, às vezes, não é.' },
  'mourning-04': { name: 'Cripta do Segundo Santuário', levels: [34, 40], about: 'Mourning enterrava os seus com o nome gravado no osso. Alguém tem lido esses nomes em voz alta.' },
} as const satisfies Record<string, { name: string; levels: readonly [number, number]; about: string }>;
export type MapId = keyof typeof MAPS;
export const FIRST_MAP: MapId = 'greenfall-01';
export const isMap = (id: string): id is MapId => Object.hasOwn(MAPS, id);
