"""Write site/demo.json (the demo library as plain SQL text) from a demo .sqlite file."""
import sqlite3, json, sys
src = sqlite3.connect(sys.argv[1]); m = sqlite3.connect(":memory:"); src.backup(m)
for (n,) in m.execute("SELECT name FROM sqlite_master WHERE type='index' AND sql IS NOT NULL").fetchall():
    m.execute(f'DROP INDEX "{n}"')
sql = "\n".join(l for l in m.iterdump() if l not in ("BEGIN TRANSACTION;", "COMMIT;"))
json.dump({"format": "zotero-wrapped-demo-sql", "sql": sql}, open(sys.argv[2], "w"))
print("wrote", sys.argv[2])
