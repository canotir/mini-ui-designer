// Mock of the claude.ai project database (claude.use("db")) for the browser tests.
// Based on the Mini Code test mock (github.com/canotir/mini-code-editor), MIT.
// window.__delay = {path: ms} delays the first snapshot of a path; window.__log lists the writes.
(() => {
  const store = new Map(); window.__store = store;
  const listeners = new Set();
  const clone = d => JSON.parse(JSON.stringify(d));
  const snapDoc = path => { const d = store.get(path); return { id:path.split('/').pop(), exists:!!d, data:() => d ? clone(d) : undefined }; };
  const colDocs = path => { const n = path.split('/').length + 1;
    const docs = [...store.keys()].filter(k => k.startsWith(path + '/') && k.split('/').length === n).sort().map(snapDoc);
    return { docs, size: docs.length, empty: !docs.length }; };
  const notify = () => setTimeout(() => { for (const l of listeners) { if (Date.now() - (l.t0 || 0) < dly(l.path)) continue; l.cb(l.kind === 'doc' ? snapDoc(l.path) : colDocs(l.path)); } }, 5); window.__log = []; const dly = p => (window.__delay && window.__delay[p]) || 5;
  window.__set = (p, d) => { if (d === null) store.delete(p); else store.set(p, clone(d)); notify(); };
  window.__get = p => store.has(p) ? clone(store.get(p)) : null;
  const docRef = path => ({ id:path.split('/').pop(), path,
    get: async () => snapDoc(path),
    set: async d => { window.__log.push('set ' + path); store.set(path, clone(d)); notify(); },
    delete: async () => { window.__log.push('del ' + path); store.delete(path); notify(); },
    onSnapshot(cb) { const l = { kind:'doc', path, cb, t0: Date.now() }; listeners.add(l); setTimeout(() => cb(snapDoc(path)), dly(path)); return () => listeners.delete(l); } });
  const col = path => ({ path, doc: id => docRef(path + '/' + id),
    onSnapshot(cb) { const l = { kind:'col', path, cb }; listeners.add(l); setTimeout(() => cb(colDocs(path)), 5); return () => listeners.delete(l); } });
  window.claude = { use: async n => n === 'db' ? { doc: docRef, collection: col } : n === 'user' ? { id: async () => 'u1' } : null };
})();
