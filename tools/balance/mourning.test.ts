import { it } from 'vitest';
import { fights } from './regions';

it('duração das lutas: mourning', () => fights('mourning'), 90000);
