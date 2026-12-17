// Fast kit selfchecks without Chrome: bundle the selfcheck entry with Remotion's own esbuild and run it in Node.
// usage (from tests/remotion-worlds-smoke): node selfcheck.mjs
import { build } from 'esbuild';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const dir = mkdtempSync(join(tmpdir(), 'kit-selfcheck-'));
const out = join(dir, 'run.mjs');
try {
  await build({
    stdin: {
      contents: `
        import { continuitySelfcheck } from '../../assets/kit/continuity';
        continuitySelfcheck();
        console.log('kit selfcheck ok');`,
      resolveDir: process.cwd(), loader: 'ts',
    },
    bundle: true, platform: 'node', format: 'esm', outfile: out, jsx: 'automatic', logLevel: 'error',
    nodePaths: [join(process.cwd(), 'node_modules')],
  });
  await import(pathToFileURL(out).href);
} finally {
  rmSync(dir, { recursive: true, force: true });
}
