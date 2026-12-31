// Fast kit selfchecks without Chrome: bundle the selfcheck entry with Remotion's own esbuild and run it in Node.
// usage (from tests/remotion-worlds-smoke): node selfcheck.mjs
import { build } from 'esbuild';
import { mkdirSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

// output lives inside node_modules so the external packages (react, remotion…) resolve from it
const dir = join(process.cwd(), 'node_modules', '.kit-selfcheck');
mkdirSync(dir, { recursive: true });
const out = join(dir, 'run.mjs');
try {
  await build({
    stdin: {
      contents: `
        import { renderToStaticMarkup } from 'react-dom/server';
        import { continuitySelfcheck } from '../../assets/kit/continuity';
        import { springMotionSelfcheck } from '../../assets/kit/spring-motion';
        import { soundTrackSelfcheck } from '../../assets/kit/sound';
        import { captionsSelfcheck } from '../../assets/kit/captions';
        import { uiSelfcheck } from '../../assets/kit/ui';
        import { wallpaperSelfcheck } from '../../assets/kit/bg';
        import { visualPlanRendererSelfcheck } from '../../assets/kit/visual-plan-renderer';
        continuitySelfcheck();
        springMotionSelfcheck();
        soundTrackSelfcheck();
        captionsSelfcheck();
        visualPlanRendererSelfcheck();
        uiSelfcheck(renderToStaticMarkup);
        wallpaperSelfcheck(renderToStaticMarkup);
        console.log('kit selfcheck ok');`,
      resolveDir: process.cwd(), loader: 'tsx',
    },
    bundle: true, packages: 'external', platform: 'node', format: 'esm', outfile: out, jsx: 'automatic', logLevel: 'error',
  });
  await import(pathToFileURL(out).href);
} finally {
  rmSync(dir, { recursive: true, force: true });
}
