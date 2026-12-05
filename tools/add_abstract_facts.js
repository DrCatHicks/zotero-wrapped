// Add precomputed abstract facts to the demo library, so the abstract cards work
// without republishing the abstracts themselves.
// usage: node tools/add_abstract_facts.js <your zotero.sqlite> <demo.sqlite>   (needs the sql.js package)
const fs = require('fs'), path = require('path');
const ZW = require(path.join(__dirname, '..', 'src', 'analyze.js'));
require(process.env.SQLJS || 'sql.js')().then(SQL => {
  const src = new SQL.Database(fs.readFileSync(process.argv[2])), demo = new SQL.Database(fs.readFileSync(process.argv[3]));
  const rows = (db, sql) => { const r = db.exec(sql)[0]; return r ? r.values : []; };
  const field = name => `SELECT d.itemID, v.value FROM itemData d JOIN fieldsCombined f ON f.fieldID=d.fieldID JOIN itemDataValues v ON v.valueID=d.valueID WHERE f.fieldName='${name}'`;
  const norm = t => String(t).toLowerCase().replace(/<[^>]+>/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const absBySrc = new Map(rows(src, field('abstractNote')));
  const byTitle = new Map(), byDoi = new Map();
  for (const [id, t] of rows(src, field('title'))) if (absBySrc.has(id)) byTitle.set(norm(t), absBySrc.get(id));
  for (const [id, d] of rows(src, field('DOI'))) if (absBySrc.has(id)) byDoi.set(String(d).toLowerCase(), absBySrc.get(id));
  const doiOf = new Map(rows(demo, field('DOI')).map(([id, d]) => [id, String(d).toLowerCase()]));
  demo.run('DROP TABLE IF EXISTS zwAbstractFacts');
  demo.run('CREATE TABLE zwAbstractFacts (itemID INTEGER PRIMARY KEY, words INT, hedges INT, claims INT, ns TEXT, bingo TEXT)');
  let n = 0;
  for (const [id, t] of rows(demo, field('title'))) {
    const abs = (doiOf.has(id) && byDoi.get(doiOf.get(id))) || byTitle.get(norm(t));
    const f = abs && ZW.abstractFacts(abs);
    if (f) { demo.run('INSERT INTO zwAbstractFacts VALUES (?,?,?,?,?,?)', [id, f.words, f.hedges, f.claims, JSON.stringify(f.ns), f.bingo]); n++; }
  }
  fs.writeFileSync(process.argv[3], Buffer.from(demo.export()));
  console.log(`abstract facts for ${n} demo items`);
});
