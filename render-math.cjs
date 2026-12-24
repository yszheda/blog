const katex = require('katex');
const input = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(input.map(([tex, displayMode]) =>
  katex.renderToString(tex, { displayMode, throwOnError: true, trust: false })
)));
