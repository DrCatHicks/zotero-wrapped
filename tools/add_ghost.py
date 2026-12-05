# invented: one ghost collection for the demo. "Book proposal" was busy in 2025 and got nothing in 2026.
# Only adds collection membership for items already saved in 2025 and already filed, so no other card changes.
import sqlite3, random, string, sys
db = sqlite3.connect(sys.argv[1])
if db.execute("SELECT 1 FROM collections WHERE collectionName='Book proposal'").fetchone(): sys.exit("already there")
key = ''.join(random.Random(7).choices(string.ascii_uppercase + string.digits, k=8))
cid = db.execute("INSERT INTO collections (collectionName,parentCollectionID,libraryID,key) VALUES ('Book proposal',NULL,1,?)", (key,)).lastrowid
picks = [r[0] for r in db.execute("""SELECT i.itemID FROM items i
  WHERE strftime('%Y', datetime(i.dateAdded,'-8 hours'))='2025' AND strftime('%m', datetime(i.dateAdded,'-8 hours')) BETWEEN '02' AND '11'
  AND i.itemID IN (SELECT itemID FROM collectionItems) AND i.itemID NOT IN (SELECT itemID FROM deletedItems)
  AND i.itemTypeID NOT IN (SELECT itemTypeID FROM itemTypesCombined WHERE typeName IN ('attachment','note','annotation'))
  ORDER BY i.itemID""")]
picks = random.Random(11).sample(picks, 12)
for n, iid in enumerate(picks):
    db.execute("INSERT INTO collectionItems (collectionID,itemID,orderIndex) VALUES (?,?,?)", (cid, iid, n))
db.commit(); print("ghost collection", cid, "with", len(picks), "items from 2025")
