// Isolated deterministic formation test; no browser or renderer is required.
import { build } from 'esbuild';
import { mkdirSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const dir = join(process.cwd(), 'node_modules', '.formation-selfcheck');
mkdirSync(dir, { recursive: true });
const out = join(dir, 'run.mjs');
try {
  await build({
    stdin: {
      contents: `
        import { formationChoreographySelfcheck } from '../../assets/kit/formation-choreography';
        formationChoreographySelfcheck();
        console.log('formation choreography selfcheck ok');
      `,
      resolveDir: process.cwd(),
      loader: 'tsx',
    },
    bundle: true,
    packages: 'external',
    platform: 'node',
    format: 'esm',
    outfile: out,
    logLevel: 'error',
  });
  await import(pathToFileURL(out).href);
} finally {
  rmSync(dir, { recursive: true, force: true });
}
