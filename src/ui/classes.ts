import type { ClassId } from '../shared/types';

/** `weapon`: a linha curta da casa. `text`: o que aparece ao escolher. */
export const classes: { id: ClassId; label: string; icon: string; weapon: string; text: string }[] = [
  { id: 'warrior', label: 'Guerreiro', icon: 'sword', weapon: 'Espada e escudo', text: 'Luta de perto. Defendendo com o escudo, corta 90% do dano, segura até golpes de lado e continua andando. Começa com mais Força e Vitalidade.' },
  { id: 'rogue', label: 'Ladino', icon: 'dagger', weapon: 'Par de adagas', text: 'Ataca e esquiva mais rápido que todos, e fere mais pelas costas. Começa com mais Agilidade e Sorte.' },
  { id: 'archer', label: 'Arqueiro', icon: 'bow', weapon: 'Arco', text: 'Ataca de longe e se mantém em movimento. Começa com mais Destreza e Agilidade.' },
  { id: 'mage', label: 'Mago', icon: 'staff', weapon: 'Cajado', text: 'Magias elementais que atingem áreas inteiras. Começa com mais Inteligência.' },
];
export const classLabel = (id: ClassId): string => classes.find((c) => c.id === id)?.label ?? '';
