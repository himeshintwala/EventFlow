import react from 'eslint-plugin-react';
import globals from 'globals';
export default [{ files: ['src/**/*.{js,jsx}'], languageOptions: { ecmaVersion: 'latest', sourceType: 'module', globals: globals.browser, parserOptions: { ecmaFeatures: { jsx: true } } }, plugins: { react }, settings: { react: { version: 'detect' } }, rules: { 'no-unused-vars': ['error', { argsIgnorePattern: '^_' }], 'react/jsx-uses-react': 'error', 'react/jsx-uses-vars': 'error', 'no-undef': 'error' } }];
