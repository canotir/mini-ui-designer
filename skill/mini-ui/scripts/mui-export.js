// Mini UI Designer: export a design to HTML and CSS files, without a browser.
// This content was generated with AI support (Claude, Anthropic) and subsequently
// checked and, where necessary, revised by a human. MIT License.
//
// Use: node scripts/mui-export.js assets/index.html <state.json> <out-folder>
//   state.json: { "docs": { "<database path>": <document data>, ... } } with meta/schema,
//   ui/style, ui/components, ui/pages and every pages/<id>. A plain object of paths works too.
// It runs the <script id="mui-core"> block of index.html, so the output equals the Export dialog.
// The vm context is not a security boundary: run only the index.html of a skill or release tag that you trust.
// Writes style.css, one .html file for each page (the first page is index.html) and prototype.html.
// Problems go to stderr. Exit code 0: written; 1: wrong input; 2: no core block.
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const SAFE_NAME = /^[a-z0-9-]{1,60}\.(html|css)$/;   // names the exporter makes; nothing else is written
const VM_TIMEOUT_MS = 20000;   // for the core block, and again for the export

function main(argv) {
  if (argv.length !== 3) {
    process.stderr.write('Use: node scripts/mui-export.js assets/index.html <state.json> <out-folder>\n');
    return 1;
  }
  const [pagePath, statePath, outDir] = argv;
  let html, text;
  try { html = fs.readFileSync(pagePath, 'utf8'); text = fs.readFileSync(statePath, 'utf8'); } catch (e) {
    process.stderr.write('Cannot read the input: ' + e.message + '\n'); return 1;
  }
  const m = /<script id="mui-core">([\s\S]*?)<\/script>/.exec(html);
  if (!m) { process.stderr.write('No <script id="mui-core"> block in ' + pagePath + '\n'); return 2; }
  let state;
  try { state = JSON.parse(text); } catch (e) { process.stderr.write('state.json is not valid JSON: ' + e.message + '\n'); return 1; }
  const isObj = v => v !== null && typeof v === 'object' && !Array.isArray(v);
  const docs = isObj(state) && isObj(state.docs) ? state.docs : state;
  if (!isObj(docs)) { process.stderr.write('state.json must be an object of database documents\n'); return 1; }
  // The core and the data live in their own context; the data is parsed there from text.
  const ctx = vm.createContext({ DOCS_JSON: JSON.stringify(docs) });
  let res;
  try {
    vm.runInContext(m[1], ctx, { timeout: VM_TIMEOUT_MS });
    res = vm.runInContext('(() => { const r = exportDesign(JSON.parse(DOCS_JSON)); return JSON.stringify(r); })()', ctx, { timeout: VM_TIMEOUT_MS });
    res = JSON.parse(res);
  } catch (e) { process.stderr.write('Export failed: ' + e.message + '\n'); return 1; }
  fs.mkdirSync(outDir, { recursive: true });
  const all = res.files.concat([{ path: 'prototype.html', content: res.prototype }]);
  for (const f of all) {
    if (!SAFE_NAME.test(f.path)) { process.stderr.write('Skipped a file with an unexpected name\n'); continue; }
    fs.writeFileSync(path.join(outDir, f.path), f.content, 'utf8');
    process.stdout.write('wrote ' + f.path + ' (' + Buffer.byteLength(f.content) + ' bytes)\n');
  }
  for (const e of res.errors) process.stderr.write('problem: ' + e + '\n');
  return 0;
}

process.exitCode = main(process.argv.slice(2));
