// Mini UI Designer: export a design to HTML and CSS files, without a browser.
// This content was generated with AI support (Claude, Anthropic) and subsequently
// checked and, where necessary, revised by a human. MIT License.
//
// Use: node tools/mui-export.js <index.html> <state.json> <out-folder>
//   state.json: { "docs": { "<database path>": <document data>, ... } } with meta/schema,
//   ui/style, ui/components, ui/pages and every pages/<id>. A plain object of paths works too.
// It runs the <script id="mui-core"> block of index.html, so the output equals the Export dialog.
// Writes style.css, one .html file for each page (the first page is index.html) and prototype.html.
// Problems go to stderr. Exit code 0: written; 1: wrong input; 2: no core block.
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const SAFE_NAME = /^[a-z0-9-]{1,60}\.(html|css)$/;   // names the exporter makes; nothing else is written
const VM_TIMEOUT_MS = 10000;

function main(argv) {
  if (argv.length !== 3) {
    process.stderr.write('Use: node tools/mui-export.js <index.html> <state.json> <out-folder>\n');
    return 1;
  }
  const [pagePath, statePath, outDir] = argv;
  const html = fs.readFileSync(pagePath, 'utf8');
  const m = /<script id="mui-core">([\s\S]*?)<\/script>/.exec(html);
  if (!m) { process.stderr.write('No <script id="mui-core"> block in ' + pagePath + '\n'); return 2; }
  let state;
  try { state = JSON.parse(fs.readFileSync(statePath, 'utf8')); } catch (e) {
    process.stderr.write('state.json is not valid JSON: ' + e.message + '\n'); return 1;
  }
  const docs = state && typeof state.docs === 'object' && state.docs !== null ? state.docs : state;
  // A fresh context: the core code sees no Node objects (no require, no process, no fs).
  const core = vm.runInNewContext(m[1] + '\n;({ exportDesign });', {}, { timeout: VM_TIMEOUT_MS });
  const res = core.exportDesign(JSON.parse(JSON.stringify(docs)));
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
