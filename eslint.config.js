import tseslint from 'typescript-eslint';

export default tseslint.config(
  ...tseslint.configs.recommended,
  {
    files: ['src/sim/**/*.ts', 'src/data/**/*.ts'],
    rules: {
      'no-restricted-imports': ['error', { patterns: ['phaser', 'react', 'react-dom', '**/game/**', '**/ui/**', '**/services/**'] }],
      'no-restricted-properties': ['error',
        { object: 'Math', property: 'random', message: 'Use o Rng com semente da simulação.' },
        { object: 'Date', property: 'now', message: 'A simulação só conhece o próprio relógio.' },
        { object: 'performance', property: 'now', message: 'A simulação só conhece o próprio relógio.' }],
    },
  },
  { files: ['src/ui/**/*.{ts,tsx}'], rules: { 'no-restricted-imports': ['error', { patterns: ['phaser', '**/sim/**', '**/game/**'] }] } },
);
