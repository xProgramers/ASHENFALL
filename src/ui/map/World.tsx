import { memo, useMemo, type ReactNode } from 'react';
import { PinIcon, type PinSign } from '../pecas';
import type { MapPin, MapView } from '../store';
import { lineBetween, placeLabels, seat, VOLTA, type Box, type Label, type Point, type Size } from './view';

/** Medidas da janela que mudam o tamanho dos sinais e das letras. */
export interface Scale { px: number; rem: number }
export type Shown = Record<'npc' | 'stone' | 'portal' | 'marker', boolean>;

/** De baixo para cima. O destino e o que está sob o cursor passam na frente dos nomes. */
const ORDER: Record<MapPin['kind'], number> = { place: 0, stone: 1, portal: 2, npc: 3, quest: 4, marker: 5, player: 8 };
const GUIDED = 6, HOVERED = 9;
/** Em pontos de arte: lado do sinal; depois, meio aro do destino e folga em volta da seta. */
export const SIDE = 19;
const RING = 14, ARROW = 12;

const pen = document.createElement('canvas').getContext('2d');
function textWidth(text: string, font: string): number {
  if (!pen) return text.length * 9;
  pen.font = font;
  return Math.ceil(pen.measureText(text).width);
}

const same = (a: Point, b: Point) => Math.abs(a.x - b.x) < 1e-4 && Math.abs(a.y - b.y) < 1e-4;
/** O destino é este sinal? Ponto do jogador vale pelo número; o resto, pelo lugar. */
export const isGuided = (guide: MapView['guide'], p: MapPin): boolean => !!guide && p.kind !== 'player' && p.kind !== 'place' && (p.marker ? guide.marker === p.marker.id : guide.marker === null && same(guide, p));
export const pinKey = (p: MapPin): string => (p.marker ? `ponto-${p.marker.id}` : `${p.kind}-${p.name}-${p.x.toFixed(4)}-${p.y.toFixed(4)}`);

const sign = (p: MapPin): PinSign => (p.marker ? p.marker.kind : p.kind === 'stone' ? (p.unlit ? 'marco' : 'marco-aceso') : p.kind === 'portal' ? 'passagem' : p.kind === 'quest' ? 'missao' : p.kind === 'npc' ? 'morador' : 'jogador');

/** O desenho do mapa, os sinais e os nomes. Não depende da posição da vista: arrastar só move a camada inteira. */
export const World = memo(function World({ map, size, scale, shown, names, hover, facing, draft }: {
  map: MapView; size: Size; scale: Scale; shown: Shown; /** Mostra também o nome de pessoas e marcos. */ names: boolean; hover: string | null; /** Para onde o jogador olha, em graus; 0 é para cima. */ facing: number; /** Ponto sendo marcado agora. */ draft: ReactNode;
}) {
  const side = SIDE * scale.px;
  const placed = useMemo(() => {
    const pins = map.pins.filter((p) => !(p.kind in shown) || shown[p.kind as keyof Shown] || isGuided(map.guide, p)).map((p) => {
      const guided = isGuided(map.guide, p), key = pinKey(p);
      return { p, key, guided, at: seat(p, size, p.kind === 'place' ? 0 : side, !!p.marker), rank: key === hover ? HOVERED : guided ? GUIDED : ORDER[p.kind] };
    });
    const bare = map.guide && !pins.some((s) => s.guided) ? { name: map.guide.name, at: seat(map.guide, size, side, false) } : null;
    return { pins, bare };
  }, [map, shown, hover, size, side]);

  const labels = useMemo(() => {
    const { rem } = scale, small = `700 ${rem}px "Alegreya Sans"`, big = `600 ${1.35 * rem}px Grenze`;
    const wanted: (Label & { key: string; text: string; place: boolean; bright: boolean })[] = [];
    for (const { p, key, guided, at, rank } of placed.pins) {
      const place = p.kind === 'place', hovered = key === hover, text = p.unlit ? 'Ainda não encontrado' : p.name;
      if (p.kind === 'player' || !(hovered || guided || place || p.kind === 'marker' || p.kind === 'portal' || (p.warp && !p.unlit) || (names && !p.unlit))) continue;
      wanted.push({ key, text, place, bright: hovered, at, rank, half: place ? 0 : side / 2, w: textWidth(text, place ? big : small) + rem * 0.3, h: (place ? 1.35 : 1.1) * rem });
    }
    if (placed.bare) wanted.push({ key: 'destino', text: placed.bare.name, place: false, bright: false, at: placed.bare.at, rank: GUIDED, half: side / 2, w: textWidth(placed.bare.name, small) + rem * 0.3, h: 1.1 * rem });
    const icon = side * 0.8, signs: Box[] = placed.pins.filter((s) => s.p.kind !== 'place').map(({ at }) => ({ x: at.x - icon / 2, y: at.y - icon / 2, w: icon, h: icon }));
    const boxes = placeLabels(wanted, size, signs);
    return wanted.flatMap((l, i) => { const b = boxes[i]; return b ? [{ ...l, b }] : []; });
  }, [placed, names, hover, size, side, scale]);

  const player = placed.pins.find((s) => s.p.kind === 'player'), goal = placed.pins.find((s) => s.guided)?.at ?? placed.bare?.at;
  const line = player && goal && lineBetween(player.at, goal, ARROW * scale.px, RING * scale.px);
  // A ordem é só de altura: trocar os sinais de lugar na página no meio de um clique o perderia.
  const css = (at: Point, rank: number) => ({ left: at.x, top: at.y, zIndex: rank });
  return (
    <>
      {/* Só amplia ponto a ponto quando cada um já ocupa quase dois na tela; menos que isso, os pontos sairiam desiguais. */}
      <img className={size.w * devicePixelRatio >= 1200 * 1.9 ? 'nitido' : undefined} src={`assets/world/mini-${map.id}.png`} alt={`Mapa: ${map.name}`} draggable={false} width={size.w} height={size.h} />
      <img className={`volta${size.w * devicePixelRatio >= 1200 * 1.9 ? ' nitido' : ''}`} src={`assets/world/volta-${map.id}.png`} alt="" draggable={false} style={{ left: (-VOLTA.x * size.w) / VOLTA.mini, top: (-VOLTA.y * size.w) / VOLTA.mini, width: size.w * (1 + (2 * VOLTA.x) / VOLTA.mini), height: size.h + (2 * VOLTA.y * size.w) / VOLTA.mini }} />
      {line && (
        <svg width={size.w} height={size.h} aria-hidden="true">
          {(['fundo', 'frente'] as const).map((c) => <line key={c} className={c} x1={line.a.x} y1={line.a.y} x2={line.b.x} y2={line.b.y} />)}
        </svg>
      )}
      {placed.pins.map(({ p, key, guided, at, rank }) => p.kind !== 'place' && (p.warp
        ? <button key={key} type="button" className="marca viaja" data-pin={key} style={css(at, rank)} aria-label={`Viajar: ${p.name}`}>{guided && <i className="aro" />}<PinIcon id={sign(p)} /></button>
        : <div key={key} className={`marca ${p.kind === 'player' ? 'eu' : ''}`} data-pin={p.kind === 'player' ? undefined : key} style={css(at, rank)}>{guided && <i className="aro" />}<PinIcon id={sign(p)} style={p.kind === 'player' ? { rotate: `${facing}deg` } : undefined} /><span className="sr-only">{p.unlit ? 'Marco ainda não encontrado' : p.name}</span></div>))}
      {placed.bare && <div className="marca" data-pin="destino" style={css(placed.bare.at, GUIDED)}><i className="aro" /><PinIcon id="destino" /></div>}
      {draft}
      {labels.map((l) => <span key={l.key} className={`nome${l.place ? ' lugar-nome' : ''}${l.bright ? ' visto' : ''}`} aria-hidden="true" style={{ left: l.b.x, top: l.b.y, width: l.b.w, height: l.b.h }}>{l.text}</span>)}
    </>
  );
});
