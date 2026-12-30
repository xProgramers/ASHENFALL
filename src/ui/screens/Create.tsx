import type { FormEvent } from 'react';
import { useEffect, useRef, useState } from 'react';
import type { ClassId, Gender } from '../../shared/types';
import { useUi } from '../store';
import { Scene } from '../Scene';
import { HeroPreview } from '../HeroPreview';
import { Icon } from '../icons';
import { CLASS_WEAPON } from '../../data';
import { nameError, normalizeName } from '../name';

const genders: { id: Gender; label: string }[] = [
  { id: 'male', label: 'Masculino' },
  { id: 'female', label: 'Feminino' },
];

const classes: { id: ClassId; label: string; icon: string; weapon: string; text: string }[] = [
  { id: 'warrior', label: 'Guerreiro', icon: 'sword', weapon: 'Espada', text: 'Luta de perto com equilíbrio entre ataque e defesa.' },
  { id: 'rogue', label: 'Ladino', icon: 'dagger', weapon: 'Adagas', text: 'Golpes rápidos em sequência, com mais chance de crítico.' },
  { id: 'archer', label: 'Arqueiro', icon: 'bow', weapon: 'Arco', text: 'Ataca de longe e se mantém em movimento.' },
  { id: 'mage', label: 'Mago', icon: 'staff', weapon: 'Cajado', text: 'Magias elementais que atingem áreas inteiras.' },
];

export function Create() {
  const startGame = useUi((s) => s.startGame);
  const goTo = useUi((s) => s.goTo);
  const [gender, setGender] = useState<Gender>('male');
  const [classId, setClassId] = useState<ClassId>('warrior');
  const [name, setName] = useState('');
  const [touched, setTouched] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const error = nameError(name);
  // Campo vazio só vira erro ao tentar começar; símbolo ou excesso avisa na hora.
  const shown = error && (touched || normalizeName(name) !== '') ? error : null;
  const chosen = classes.find((c) => c.id === classId);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') goTo('title'); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [goTo]);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    if (error) {
      setTouched(true);
      input.current?.focus();
      return;
    }
    startGame({ name: normalizeName(name), gender, classId });
  };

  return (
    <main className="screen create">
      <Scene />
      <form className="slab create-form" onSubmit={submit} noValidate>
        <h1>Novo personagem</h1>

        <div className="field">
          <label htmlFor="hero-name">Nome</label>
          <input
            ref={input} id="hero-name" type="text" autoFocus autoComplete="off" spellCheck={false}
            value={name} aria-invalid={shown !== null} aria-describedby="hero-name-help"
            onChange={(e) => setName(e.target.value)}
            // O jogo escuta teclas na janela; digitar W, A, S ou D aqui não pode chegar até ele.
            onKeyDown={(e) => { if (e.key !== 'Escape') e.stopPropagation(); }}
          />
          <p id="hero-name-help" className={shown ? 'help error' : 'help'} aria-live="polite">
            {shown ?? 'Até 16 letras, números ou espaços'}
          </p>
        </div>

        <fieldset className="field">
          <legend>Gênero</legend>
          <div className="choices two">
            {genders.map((g) => (
              <label key={g.id} className="choice">
                <input type="radio" name="gender" checked={gender === g.id} onChange={() => setGender(g.id)} />
                <span>{g.label}</span>
              </label>
            ))}
          </div>
          <p className="help">Muda só a aparência.</p>
        </fieldset>

        <fieldset className="field" aria-describedby="class-detail class-note">
          <legend>Classe inicial</legend>
          <div className="choices four">
            {classes.map((c) => (
              <label key={c.id} className="choice tall">
                <input type="radio" name="class" checked={classId === c.id} onChange={() => setClassId(c.id)} />
                <span><Icon id={c.icon} />{c.label}</span>
              </label>
            ))}
          </div>
          <p id="class-detail" className="class-detail" aria-live="polite">
            <strong>{chosen?.weapon}.</strong> {chosen?.text}
          </p>
          <p id="class-note" className="help">
            A classe é só o ponto de partida. Qualquer personagem pode usar qualquer arma, armadura e habilidade depois.
          </p>
        </fieldset>

        <p className="notice">
          Todos levam espada, arco e cajado e trocam com 1, 2 e 3. As adagas ainda não existem: por enquanto, o Ladino começa com a espada. O progresso ainda não é salvo.
        </p>

        <div className="form-actions">
          <button type="submit" className="action primary">Começar</button>
          <button type="button" className="action" onClick={() => goTo('title')}>Voltar</button>
        </div>
      </form>
      <HeroPreview gender={gender} weapon={CLASS_WEAPON[classId]} />
    </main>
  );
}
