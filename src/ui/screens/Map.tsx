import { useEffect, useLayoutEffect, useMemo, useRef, useState, type KeyboardEvent, type MouseEvent, type PointerEvent } from 'react';
import type { MarkerKind } from '../../shared/types';
import { EditPoint, MAX_POINTS, NewPoint, SpotCard } from '../map/Balloon';
import { isGuided, pinKey, SIDE, World, type Scale, type Shown } from '../map/World';
import { clampCamera, CLICK_SLACK, offsetOf, onMap, PAN_STEP, panBy, seat, toMap, worldSize, ZOOM, zoomBy, type Camera, type Point, type Size } from '../map/view';
import { Mini, PanelScreen, PinIcon, type PinSign } from '../pecas';
import type { MapPin, MapView } from '../store';
import { useUi } from '../store';

const TOGGLES: [keyof Shown, string, PinSign][] = [['npc', 'Moradores', 'morador'], ['stone', 'Marcos', 'marco-aceso'], ['portal', 'Passagens', 'passagem'], ['marker', 'Seus pontos', 'flag']];
const ARROWS: Partial<Record<string, Point>> = { ArrowLeft: { x: -1, y: 0 }, ArrowRight: { x: 1, y: 0 }, ArrowUp: { x: 0, y: -1 }, ArrowDown: { x: 0, y: 1 } };
/** Quanto a roda precisa girar para um passo: um dente do mouse passa disto; o toque no painel do notebook soma. */
const WHEEL = 60;
/** Nome do destino escolhido com o botão direito num lugar sem sinal. */
const SPOT_NAME = 'Lugar escolhido';

type Talk = { mode: 'new'; x: number; y: number } | { mode: 'pin'; key: string };

/** Mapa de cada lugar já visitado: marcar pontos, escolher um destino e, junto de um marco, viajar. */
export function MapScreen() {
  const maps = useUi((s) => s.maps);
  const here = maps.find((m) => m.here);
  return <PanelScreen panel="map" titleId="map-title" className="mapa-tela">{here ? <Atlas maps={maps} here={here} /> : <p className="ajuda">O mapa ainda não está pronto.</p>}</PanelScreen>;
}

const middle = (m: MapView): Point => m.pins.find((p) => p.kind === 'player') ?? { x: 0.5, y: 0.5 };
const shift = (p: Point) => `translate(${p.x}px, ${p.y}px)`;
const isTyping = (t: EventTarget | null) => t instanceof HTMLInputElement && t.type === 'text';

/** Tamanho da vista e dos sinais, medidos na tela. */
function useMeasure() {
  const ref = useRef<HTMLDivElement>(null), [m, setM] = useState<{ view: Size; scale: Scale }>({ view: { w: 0, h: 0 }, scale: { px: 2, rem: 16 } });
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    const read = () => setM({ view: { w: el.clientWidth, h: el.clientHeight }, scale: { px: parseFloat(getComputedStyle(el).getPropertyValue('--px')) || 2, rem: parseFloat(getComputedStyle(document.documentElement).fontSize) } });
    read();
    const watch = new ResizeObserver(read);
    watch.observe(el);
    return () => watch.disconnect();
  }, []);
  return { ref, ...m };
}

function Atlas({ maps, here }: { maps: MapView[]; here: MapView }) {
  const request = useUi((s) => s.request);
  const facing = useUi((s) => Math.round(((s.radar?.facing ?? -Math.PI / 2) * 180) / Math.PI / 45) * 45 + 90);
  const [picked, setPicked] = useState(here.id);
  const map = maps.find((m) => m.id === picked && m.known) ?? here;
  const { ref, view, scale } = useMeasure();
  const [camera, setCamera] = useState<Camera>({ zoom: ZOOM.open, ...middle(here) });
  const [shown, setShown] = useState<Shown>({ npc: true, stone: true, portal: true, marker: true });
  const [hover, setHover] = useState<string | null>(null);
  const [talk, setTalk] = useState<Talk | null>(null);
  const [kind, setKind] = useState<MarkerKind>('flag');
  const [dragging, setDragging] = useState(false);
  const drag = useRef<{ id: number; from: Point; last: Point; moved: boolean } | null>(null);
  /** O foco inicial é do código, não de quem usa: o contorno só aparece depois da primeira tecla. */
  const [quiet, setQuiet] = useState(true);

  const { ratio } = map, ready = view.w > 0;
  const cam = clampCamera(camera, view, ratio), size = useMemo(() => worldSize(view, ratio, cam.zoom), [view, ratio, cam.zoom]), corner = offsetOf(cam, view, ratio);
  /** Onde a vista está no meio de um arrasto. Só a camada anda; o React fica sabendo ao soltar. */
  const live = useRef<Camera | null>(null), layer = useRef<HTMLDivElement>(null);
  const settle = () => { if (live.current) setCamera(live.current); live.current = null; };
  const move = (f: (c: Camera) => Camera) => { settle(); setCamera((c) => f(clampCamera(c, view, ratio))); };
  const zoom = (dir: 1 | -1, at?: Point) => { setHover(null); move((c) => zoomBy(c, view, ratio, dir, at)); };
  const centre = () => { setTalk(null); setPicked(here.id); setCamera({ zoom: cam.zoom, ...middle(here) }); };
  const close = () => { setTalk(null); ref.current?.focus({ preventScroll: true }); };
  const openMap = (id: string) => { const m = maps.find((k) => k.id === id); if (!m) return; setTalk(null); setHover(null); setPicked(id); setCamera({ zoom: cam.zoom, ...middle(m) }); };

  const points = maps.flatMap((m) => m.pins.flatMap((p) => (p.marker ? [{ map: m, p, marker: p.marker }] : []))).sort((a, b) => Number(b.map === map) - Number(a.map === map));
  const travelling = maps.some((m) => m.pins.some((p) => p.warp));

  const follow = (to: { x: number; y: number; name: string; marker: number | null } | null) => request({ type: 'guide', to: to && { map: map.id, ...to } });
  const followPin = (p: MapPin) => { follow(isGuided(map.guide, p) ? null : { x: p.x, y: p.y, name: p.name || 'Marco', marker: p.marker?.id ?? null }); };
  const findPin = (key: string | undefined) => (key ? map.pins.find((p) => pinKey(p) === key) : undefined);
  const inView = (e: { clientX: number; clientY: number }): Point => { const b = ref.current?.getBoundingClientRect(); return { x: e.clientX - (b?.left ?? 0), y: e.clientY - (b?.top ?? 0) }; };
  const keyAt = (t: EventTarget | null) => (t instanceof Element ? t.closest<HTMLElement>('[data-pin]')?.dataset['pin'] : undefined);

  /** Clique, ou Enter com o mapa em foco, num ponto da vista. */
  const act = (key: string | undefined, at: Point) => {
    const pin = findPin(key);
    if (pin?.warp) { request({ type: 'warp', ...pin.warp }); return; }
    if (key === 'destino') { setTalk(talk ? null : { mode: 'pin', key }); return; }
    if (pin && key) { setTalk(talk?.mode === 'pin' && talk.key === key ? null : { mode: 'pin', key }); return; }
    // Com um balão aberto, clicar fora só desiste dele. No cenário em volta não há o que marcar.
    setTalk(talk || !onMap(cam, view, ratio, at) ? null : { mode: 'new', ...toMap(cam, view, ratio, at) });
  };
  const onClick = (e: MouseEvent) => { const dragged = drag.current?.moved; drag.current = null; if (!dragged) act(keyAt(e.target), inView(e)); };
  const onContext = (e: MouseEvent) => {
    e.preventDefault();
    setTalk(null);
    const key = keyAt(e.target), pin = findPin(key);
    if (key === 'destino') follow(null);
    else if (pin) followPin(pin);
    else if (onMap(cam, view, ratio, inView(e))) follow({ ...toMap(cam, view, ratio, inView(e)), name: SPOT_NAME, marker: null });
  };

  const onDown = (e: PointerEvent) => { setQuiet(true); if (e.button === 0) { const p = { x: e.clientX, y: e.clientY }; drag.current = { id: e.pointerId, from: p, last: p, moved: false }; } };
  const onMove = (e: PointerEvent) => {
    const d = drag.current;
    if (!d || d.id !== e.pointerId || !(e.buttons & 1)) return;
    if (!d.moved) {
      if (Math.hypot(e.clientX - d.from.x, e.clientY - d.from.y) < CLICK_SLACK) return;
      d.moved = true;
      setDragging(true); setHover(null);
      e.currentTarget.setPointerCapture(e.pointerId);
    }
    const dx = d.last.x - e.clientX, dy = d.last.y - e.clientY;
    d.last = { x: e.clientX, y: e.clientY };
    // Com um balão aberto, ele anda junto.
    if (talk) { move((c) => panBy(c, view, ratio, dx, dy)); return; }
    live.current = panBy(live.current ?? cam, view, ratio, dx, dy);
    if (layer.current) layer.current.style.transform = shift(offsetOf(live.current, view, ratio));
  };
  const onUp = () => { settle(); setDragging(false); };

  const onMapKey = (e: KeyboardEvent) => {
    setQuiet(false);
    const way = ARROWS[e.key];
    if (way) {
      // Sem isto, a tela trocaria o foco de lugar.
      e.preventDefault(); e.stopPropagation();
      move((c) => panBy(c, view, ratio, way.x * PAN_STEP, way.y * PAN_STEP));
    } else if (e.key === 'Enter' && e.target === e.currentTarget) {
      e.preventDefault(); e.stopPropagation();
      const b = e.currentTarget.getBoundingClientRect(), at = { x: view.w / 2, y: view.h / 2 };
      act(keyAt(document.elementFromPoint(b.left + at.x, b.top + at.y)), at);
    }
  };

  // Valem com o foco em qualquer lugar da tela, até quando um botão apagado o perdeu.
  const keys = useRef<(e: globalThis.KeyboardEvent) => void>(() => {});
  const wheel = useRef<(e: WheelEvent) => void>(() => {}), turned = useRef(0);
  useEffect(() => {
    keys.current = (e) => {
      if (isTyping(e.target) || e.ctrlKey || e.metaKey || e.altKey) return;
      const way = e.target === document.body ? ARROWS[e.key] : undefined;
      if (e.key === '+' || e.key === '=') zoom(1);
      else if (e.key === '-' || e.key === '_') zoom(-1);
      else if (e.key === 'Home') centre();
      else if (way) move((c) => panBy(c, view, ratio, way.x * PAN_STEP, way.y * PAN_STEP));
      else return;
      e.preventDefault();
    };
    wheel.current = (e) => {
      e.preventDefault();
      const by = e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 100 : 1);
      turned.current = Math.sign(by) === Math.sign(turned.current) ? turned.current + by : by;
      if (Math.abs(turned.current) < WHEEL) return;
      zoom(turned.current < 0 ? 1 : -1, inView(e));
      turned.current = 0;
    };
  });
  useEffect(() => {
    const el = ref.current, onKey = (e: globalThis.KeyboardEvent) => keys.current(e), onWheel = (e: WheelEvent) => wheel.current(e);
    window.addEventListener('keydown', onKey);
    // O React escuta a roda sem poder segurar a página; aqui precisa.
    el?.addEventListener('wheel', onWheel, { passive: false });
    el?.focus({ preventScroll: true });
    return () => { window.removeEventListener('keydown', onKey); el?.removeEventListener('wheel', onWheel); };
  }, [ref]);

  const fresh = talk?.mode === 'new' && points.length < MAX_POINTS ? talk : null;
  const draft = useMemo(() => {
    if (!fresh) return null;
    const at = seat(fresh, size, SIDE * scale.px, true);
    return <div className="marca" style={{ left: at.x, top: at.y, zIndex: 9 }}><PinIcon id={kind} /></div>;
  }, [fresh, kind, size, scale]);

  const balloon = () => {
    if (!talk) return null;
    const pin = talk.mode === 'pin' ? findPin(talk.key) : undefined, bare = talk.mode === 'pin' && talk.key === 'destino' ? map.guide : null, spot = talk.mode === 'new' ? talk : (pin ?? bare);
    if (!spot) return null;
    const place = { at: { x: corner.x + spot.x * size.w, y: corner.y + spot.y * size.h }, view, gap: 14 * scale.px, onClose: close };
    if (talk.mode === 'new') {
      return <NewPoint key={`${talk.x}-${talk.y}`} {...place} kind={kind} onKind={setKind} full={points.length >= MAX_POINTS} onMark={(name, go) => { request({ type: 'addMarker', map: map.id, x: talk.x, y: talk.y, kind, name, follow: go }); setShown((s) => ({ ...s, marker: true })); close(); }} />;
    }
    if (!pin) return <SpotCard key="destino" {...place} title={bare?.name ?? ''} followed onFollow={() => { follow(null); close(); }} />;
    const followed = isGuided(map.guide, pin), go = () => { followPin(pin); close(); }, { marker } = pin;
    if (marker) return <EditPoint key={marker.id} {...place} name={pin.name} kind={marker.kind} followed={followed} onFollow={go} onRemove={() => { request({ type: 'removeMarker', id: marker.id }); close(); }} onEdit={(name, k) => request({ type: 'editMarker', id: marker.id, name, kind: k })} />;
    const note = pin.kind !== 'stone' || pin.unlit ? undefined : travelling ? 'Você está neste marco.' : 'Para viajar, aperte G junto de um marco aceso.';
    return <SpotCard key={talk.key} {...place} title={pin.unlit ? 'Ainda não encontrado' : pin.name} note={note} followed={followed} onFollow={pin.unlit && !followed ? null : go} />;
  };

  return (
    <div className="mapa-colunas">
      <aside className="mapa-lado">
        <h3>Lugares <small aria-hidden="true">níveis</small></h3>
        <nav className="recuo" aria-label="Lugares">
          {maps.map((m) => (
            <button key={m.id} type="button" className="linha lugar" aria-pressed={m === map} disabled={!m.known} onClick={() => openMap(m.id)}>
              <span>{m.known ? m.name : 'Lugar desconhecido'}{m.here && <><PinIcon id="jogador" small /><span className="sr-only">, você está aqui</span></>}</span>
              <small><span className="sr-only">Níveis </span>{m.levels.replace('Níveis ', '')}</small>
            </button>
          ))}
        </nav>
        <h3 id="seus-pontos">Seus pontos <small>{points.length} de {MAX_POINTS}</small></h3>
        <div className="recuo" role="group" aria-labelledby="seus-pontos">
          {points.length === 0 && <p className="ajuda">Clique no mapa para marcar um ponto.</p>}
          {points.map(({ map: m, p, marker }) => {
            const followed = isGuided(m.guide, p), key = pinKey(p), away = m !== map, state = [followed && 'Seguindo', away && 'Em outro lugar'].filter(Boolean).join('. ');
            return (
              <button key={key} type="button" className="linha ponto" aria-label={`Seu ponto: ${p.name}${state ? `. ${state}` : ''}`} aria-pressed={followed || (talk?.mode === 'pin' && talk.key === key)}
                onClick={() => { setShown((s) => ({ ...s, marker: true })); setPicked(m.id); setCamera({ zoom: cam.zoom, x: p.x, y: p.y }); setTalk({ mode: 'pin', key }); }}>
                <PinIcon id={marker.kind} /><span>{p.name}{state && <small>{state}</small>}</span>{followed && <Mini id="seguir" />}
              </button>
            );
          })}
        </div>
      </aside>
      <div className="mapa-corpo">
        <div className="papel">
          <div ref={ref} className={`vista${dragging ? ' arrasta' : ''}${quiet ? ' quieta' : ''}`} tabIndex={0} role="group" aria-label="Mapa. Setas movem, mais e menos aproximam, Enter marca no centro." onKeyDown={onMapKey}
            onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp} onClick={onClick} onContextMenu={onContext}
            onPointerOver={(e) => { if (!drag.current?.moved || !e.buttons) setHover(keyAt(e.target) ?? null); }} onPointerLeave={() => setHover(null)}
            onFocus={(e) => { const p = e.target !== e.currentTarget && e.target.matches(':focus-visible') && findPin(keyAt(e.target)); if (p) { setHover(pinKey(p)); setCamera({ zoom: cam.zoom, x: p.x, y: p.y }); } }}>
            {ready && <div ref={layer} className="mundo" style={{ width: size.w, height: size.h, transform: shift(corner) }}><World map={map} size={size} scale={scale} shown={shown} names={cam.zoom >= ZOOM.names} hover={talk?.mode === 'pin' && talk.key === hover ? null : hover} facing={facing} draft={draft} /></div>}
            <i className="mira" aria-hidden="true" />
          </div>
          <div className="lupa">
            <button type="button" className="botao quadrado" aria-label="Aproximar" title="Aproximar" disabled={cam.zoom >= ZOOM.max} onClick={() => zoom(1)}><Mini id="mais" /></button>
            <output className="dica" aria-label="Aproximação">{Math.round(cam.zoom * 100)}%</output>
            <button type="button" className="botao quadrado" aria-label="Afastar" title="Afastar" disabled={cam.zoom <= ZOOM.min} onClick={() => zoom(-1)}><Mini id="menos" /></button>
            <button type="button" className="botao quadrado" aria-label="Centrar em mim" title="Centrar em mim" onClick={centre}><Mini id="centro" /></button>
          </div>
          {ready && balloon()}
        </div>
        <footer className="mapa-pe">
          <div className="filtros" role="group" aria-label="Mostrar no mapa">
            {TOGGLES.map(([id, label, icon]) => <label key={id} className={shown[id] ? undefined : 'nao'}><input type="checkbox" className="sr-only" checked={shown[id]} onChange={(e) => { const on = e.target.checked; setTalk(null); setShown((s) => ({ ...s, [id]: on })); }} /><PinIcon id={icon} small />{label}</label>)}
          </div>
          <p>{travelling ? 'Clique num marco aceso para viajar até ele.' : 'Clique para marcar. Botão direito para ir até lá.'}</p>
        </footer>
      </div>
    </div>
  );
}
