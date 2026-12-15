# ADR 0002: Frontend linting

Date: 2026-12-15
Status: accepted for the Phase 1 foundation.

Next.js 16 documents ESLint and Biome as supported lint options. The current ESLint 10 release does not fit the peer ranges of the Next ESLint preset and its React plugins. ESLint 9.39.5 fits those ranges but is marked unsupported by its publisher.

Use Biome 2.6.11 for frontend linting and formatting, with TypeScript 6.0.3 checked separately by the TypeScript compiler. Next.js documents Biome as an option; the project keeps Next.js, strict TypeScript, and the requested test tools unchanged.

Sources: [Next.js lint setup](https://nextjs.org/docs/app/getting-started/installation), [Biome package and version](https://www.npmjs.com/package/@biomejs/biome), [ESLint version support](https://eslint.org/version-support).