// Emit .br siblings for the built UI assets so the web server can serve the
// densest encoding the browser supports. The UI build already emits .gz
// siblings; this adds brotli next to them using node's built-in zlib, for
// every file webpack considered worth compressing except source maps (which
// browsers only fetch with devtools open).
import { promises as fs } from 'node:fs';
import { join } from 'node:path';
import { brotliCompress, constants } from 'node:zlib';
import { promisify } from 'node:util';

const compress = promisify(brotliCompress);
const root = process.argv[2];
if (!root) {
  console.error('usage: node precompress-brotli.mjs <build-dir>');
  process.exit(1);
}

async function* walk(dir) {
  for (const entry of await fs.readdir(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) yield* walk(path);
    else yield path;
  }
}

let count = 0;
for await (const path of walk(root)) {
  if (!path.endsWith('.gz') || path.endsWith('.map.gz')) continue;
  const original = path.slice(0, -3);
  const target = `${original}.br`;
  try {
    await fs.access(target);
    continue;
  } catch {}
  let data;
  try {
    data = await fs.readFile(original);
  } catch {
    // stale .gz sibling with no original (e.g. the renamed index page)
    continue;
  }
  const compressed = await compress(data, {
    params: {
      [constants.BROTLI_PARAM_QUALITY]: 11,
      [constants.BROTLI_PARAM_SIZE_HINT]: data.length,
    },
  });
  await fs.writeFile(target, compressed);
  count += 1;
}
console.log(`brotli precompression: ${count} files written under ${root}`);
