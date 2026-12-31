import type { FormEvent } from 'react';
import { useEffect, useRef, useState } from 'react';
import type { ClassId, Gender } from '../../shared/types';
import { useUi } from '../store';
import { Scene } from '../Scene';
import { HeroPreview } from '../HeroPreview';
import { Icon } from '../pecas';
import { classes } from '../classes';
import { nameError, normalizeName } from '../name';

const genders: { id: Gender; label: string }[] = [
  { id: 'male', label: 'Masculino' },
  { id: 'female', label: 'Feminino' },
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
    <main className="screen criar">
      <Scene />
      <form className="painel" onSubmit={submit} noValidate>
        <div className="recuo palco"><HeroPreview gender={gender} classId={classId} /></div>
        <div className="escolhas">
          <h1>Novo personagem</h1>

          <div className="campo">
            <label htmlFor="hero-name">Nome</label>
            <input
              ref={input} id="hero-name" type="text" autoFocus autoComplete="off" spellCheck={false}
              value={name} aria-invalid={shown !== null} aria-describedby="hero-name-help"
              onChange={(e) => setName(e.target.value)}
              // O jogo escuta teclas na janela; digitar W, A, S ou D aqui não pode chegar até ele.
              onKeyDown={(e) => { if (e.key !== 'Escape') e.stopPropagation(); }}
            />
            <p id="hero-name-help" className={shown ? 'pior' : 'ajuda'} aria-live="polite">
              {shown ?? 'Até 16 letras, números ou espaços'}
            </p>
          </div>

          <fieldset className="campo">
            <legend>Gênero</legend>
            <div className="ao-lado">
              <div className="opcoes">
                {genders.map((g) => (
                  <label key={g.id} className="botao">
                    <input type="radio" name="gender" checked={gender === g.id} onChange={() => setGender(g.id)} />
                    <span>{g.label}</span>
                  </label>
                ))}
              </div>
              <p className="ajuda">Muda só a aparência.</p>
            </div>
          </fieldset>

          <fieldset className="campo" aria-describedby="class-detail class-note">
            <legend>Classe inicial</legend>
            <div className="classes">
              {classes.map((c) => (
                <label key={c.id} className="classe">
                  <input type="radio" name="class" checked={classId === c.id} onChange={() => setClassId(c.id)} />
                  <i className="casa"><Icon id={c.icon} /></i>
                  <span><strong>{c.label}</strong><small>{c.weapon}</small></span>
                </label>
              ))}
            </div>
            <p id="class-detail" className="recuo detalhe" aria-live="polite">{chosen?.text}</p>
            <p id="class-note" className="ajuda">
              A classe é só o ponto de partida: qualquer personagem usa qualquer arma, armadura e habilidade. São oito tipos de arma, e você leva três para a luta.
            </p>
          </fieldset>

          <div className="acoes">
            <button type="submit" className="botao principal">Começar</button>
            <button type="button" className="botao" onClick={() => goTo('title')}>Voltar</button>
          </div>
        </div>
      </form>
    </main>
  );
}
