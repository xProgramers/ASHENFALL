import Phaser from 'phaser';
import { loadFinds, readyFinds } from '../views/FindsView';
import { useUi } from '../../ui/store';
import { getManifest, preloadCharacter } from '../assets/characters';
import { CLASS_WEAPON, ENEMIES } from '../../data';
import { MAPS } from '../../data/world/maps';
import { NPCS } from '../../data/world/npcs';
import { heroOf, lookOf, type HeroId } from '../../shared/wardrobe/names';
import { newHero } from '../../sim/progression/hero';
import { HeroSkin } from '../assets/HeroSkin';
import { createEffectTextures } from '../effects/Effects';
import { createDropTextures, loadItemArt } from '../views/DropsView';
import { FX } from '../effects/Sprites';
import { crispTexture } from '../world/WorldView';

/** Resumo de cada mapa (lugares, passagens e moradores): é tudo o que se sabe de um mapa sem entrar nele. */
export const indexKey = (id: string): string => `lugares-${id}`;
const PEOPLE = [...new Set(Object.values(ENEMIES).map((e) => e.sprite)), ...Object.values(NPCS).map((n) => n.sprite)];

/** O que vale para o jogo inteiro. Os mapas ficam para a `MapScene`, um de cada vez. */
export class PreloadScene extends Phaser.Scene {
  constructor() { super('preload'); }

  preload(): void {
    this.load.on('progress', (p: number) => useUi.setState({ loadingProgress: p * COMMON_SHARE }));
    this.load.on('loaderror', loadFailed);
    for (const m of Object.keys(MAPS)) this.load.json(indexKey(m), `assets/world/${m}.lugares.json`);
    preloadCharacter(this, heroId());
    const { character, session } = useUi.getState(), classId = character?.classId ?? 'warrior', hero = session?.hero ?? newHero(CLASS_WEAPON[classId], classId);
    HeroSkin.of(this.game).wear(heroId(), lookOf(hero.inventory.gear), hero.weapon, hero.quick);
    for (const id of PEOPLE) preloadCharacter(this, id);
    loadItemArt(this);
    loadFinds(this);
    this.load.atlas(FX, 'assets/effects/fx.png', 'assets/effects/fx.json');
  }

  create(): void {
    if (useUi.getState().fatalError) return;
    getManifest(this, heroId());
    for (const id of PEOPLE) { getManifest(this, id); crispTexture(this, `${id}-body`); }
    crispTexture(this, FX);
    createEffectTextures(this);
    readyFinds(this);
    createDropTextures(this);
    HeroSkin.of(this.game).whenReady((ok) => {
      if (ok) this.scene.start('map', { from: COMMON_SHARE });
      else useUi.setState({ fatalError: 'Não foi possível carregar o vestuário do personagem. Reinstale o jogo se o problema continuar.' });
    });
  }
}

/** Parte da barra que cabe ao que é comum; o resto é o mapa. */
const COMMON_SHARE = 0.6;

export function loadFailed(f: Phaser.Loader.File): void {
  useUi.setState({ fatalError: `Não foi possível carregar o arquivo "${f.url}". Reinstale o jogo se o problema continuar.` });
}

export function heroId(): HeroId {
  return heroOf(useUi.getState().character?.gender);
}
