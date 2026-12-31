import { it } from 'vitest';
import { fights } from './regions';

it('duração das lutas: greenfall', () => fights('greenfall'), 90000);
