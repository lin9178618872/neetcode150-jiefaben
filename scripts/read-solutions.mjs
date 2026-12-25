import { readFileSync } from 'node:fs';
import { gunzipSync, inflateRawSync } from 'node:zlib';

const root = new URL('../dist/', import.meta.url);
const html = readFileSync(new URL('index.html', root), 'utf8');
const decode = data => JSON.parse(gunzipSync(Buffer.from(data, 'base64')));
const readScript = filename => readFileSync(new URL(filename, root), 'utf8');
const questions = decode(html.match(/id="nc-data" data-z="gzip">([^<]+)/)[1]);
const catalogue = decode(readScript('zt/question-catalog.js').match(/"([^"]+)"/)[1]);
const dictionary = Buffer.from(html.match(/id="nc-zdict">([^<]+)/)[1], 'base64');
const details = new Map();
const result = [];

for (const question of [...questions, ...catalogue]) {
  const tag = question.src || 'nc';
  if (!['nc', 'carl', 'ext'].includes(tag)) continue;
  if (question.z) {
    const [offset, length, , key] = question.z;
    if (!details.has(key)) {
      details.set(key, Buffer.from(readScript('zt/details/' + key + '.js').match(/, "([^"]+)"/)[1], 'base64'));
    }
    const buffer = details.get(key).subarray(offset, offset + length);
    const { s: solutions } = JSON.parse(inflateRawSync(buffer, { dictionary }));
    question.sols.forEach((sol, i) => Object.assign(sol, solutions[i]));
  }
  for (const sol of question.sols) {
    if (typeof sol.c === 'string' && sol.c.trim()) result.push({ id: question.id, tag, lang: sol.l, code: sol.c });
  }
}
process.stdout.write(JSON.stringify(result));
