import js from '@eslint/js'
import reactHooks from 'eslint-plugin-react-hooks'
import globals from 'globals'
import tseslint from 'typescript-eslint'

export default tseslint.config(
  {ignores: ['dist', 'node_modules']},
  {
    files: ['**/*.{ts,tsx}'],
    extends: [js.configs.recommended, ...tseslint.configs.strictTypeChecked],
    languageOptions: {
      globals: globals.browser,
      parserOptions: {projectService: true, tsconfigRootDir: import.meta.dirname},
    },
    plugins: {'react-hooks': reactHooks},
    rules: {
      ...reactHooks.configs.recommended.rules,
      '@typescript-eslint/restrict-template-expressions': ['error', {allowNumber: true}],
      'no-restricted-syntax': [
        'error',
        {selector: 'ClassDeclaration', message: 'Классы не используются.'},
        {selector: 'ExportDefaultDeclaration', message: 'Только именованный экспорт.'},
        {selector: "CallExpression[callee.name='useMemo']", message: 'Без ручных мемо.'},
        {selector: "CallExpression[callee.name='useCallback']", message: 'Без ручных мемо.'},
      ],
    },
  },
  {files: ['vite.config.ts', 'eslint.config.js'], rules: {'no-restricted-syntax': 'off'}},
  {files: ['eslint.config.js'], extends: [tseslint.configs.disableTypeChecked]},
)
