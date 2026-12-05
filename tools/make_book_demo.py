"""Demo library built from the reference list of The Psychology of Software Teams.
Copies only public bibliographic metadata (type, title, creators, date, venue, DOI) from Cat's
'Psychology of Software Teams References' collection and its chapter subcollections.
Everything about *behavior* (when saved, opened, highlighted) is invented. No notes, annotation
text, tags, URLs, attachments or other collections are copied. No real paper is marked retracted."""
import sqlite3, random, string, datetime as dt, os, sys

random.seed(2026)
# usage: python3 make_book_demo.py <your zotero.sqlite> <Zotero schema userdata.sql> <output.sqlite>
SRC, SCHEMA, OUT = sys.argv[1:4]
ROOT = 42  # Psychology of Software Teams References (group library)

src = sqlite3.connect(SRC)
q = lambda s, *a: src.execute(s, a).fetchall()
chapters = {cid: name for cid, name in q("SELECT collectionID, collectionName FROM collections WHERE parentCollectionID=?", ROOT)}
membership = {}
for cid, iid in q("SELECT collectionID, itemID FROM collectionItems WHERE collectionID IN (%s) AND itemID NOT IN (SELECT itemID FROM deletedItems)" % ",".join(map(str, [ROOT, *chapters]))):
    membership.setdefault(iid, set()).add(cid)
SKIP = {"attachment", "note", "annotation"}
items = []
for iid, typ in q("SELECT i.itemID, t.typeName FROM items i JOIN itemTypesCombined t USING(itemTypeID) WHERE i.itemID IN (%s)" % ",".join(map(str, membership))):
    if typ in SKIP:
        continue
    items.append({"id": iid, "type": typ, "cols": membership[iid] - {ROOT}})
FIELDS = ["title", "date", "publicationTitle", "proceedingsTitle", "conferenceName", "repository",
          "websiteTitle", "bookTitle", "publisher", "DOI"]
data = {}
for iid, f, v in q("SELECT d.itemID, f.fieldName, v.value FROM itemData d JOIN fieldsCombined f USING(fieldID) JOIN itemDataValues v USING(valueID) WHERE f.fieldName IN (%s)" % ",".join(f"'{x}'" for x in FIELDS)):
    data.setdefault(iid, {})[f] = v
creators = {}
for iid, first, last, mode, ctype, order in q("""SELECT ic.itemID, c.firstName, c.lastName, c.fieldMode, ct.creatorType, ic.orderIndex
    FROM itemCreators ic JOIN creators c USING(creatorID) JOIN creatorTypes ct USING(creatorTypeID) ORDER BY ic.itemID, ic.orderIndex"""):
    creators.setdefault(iid, []).append((first, last, mode, ctype, order))
import re
JUNK = re.compile(r"^(apa psycnet|just a moment|redirecting|access denied|page not found|sign in|sciencedirect)", re.I)
items = [it for it in items if data.get(it["id"], {}).get("title") and not JUNK.match(data[it["id"]]["title"].strip())
         and "young children" not in data[it["id"]]["title"].lower()]  # left out of the demo by request
print("items with titles:", len(items), "chapters:", sorted(chapters.values()))

# ---------- new database on Zotero's real schema ----------
if os.path.exists(OUT):
    os.remove(OUT)
db = sqlite3.connect(OUT)
db.executescript(open(SCHEMA).read())
types = sorted({it["type"] for it in items} | {"attachment", "note", "annotation"})
for i, t in enumerate(types, 1):
    db.execute("INSERT INTO itemTypes VALUES (?,?,NULL,1)", (i, t)); db.execute("INSERT INTO itemTypesCombined VALUES (?,?,1,0)", (i, t))
TYPE = {t: i for i, t in enumerate(types, 1)}
for i, f in enumerate(FIELDS, 1):
    db.execute("INSERT INTO fields VALUES (?,?,NULL)", (i, f)); db.execute("INSERT INTO fieldsCombined VALUES (?,?,NULL,NULL,0)", (i, f))
FIELD = {f: i for i, f in enumerate(FIELDS, 1)}
ctypes = sorted({c[3] for cs in creators.values() for c in cs} | {"author"})
for i, c in enumerate(ctypes, 1):
    db.execute("INSERT INTO creatorTypes VALUES (?,?)", (i, c))
CT = {c: i for i, c in enumerate(ctypes, 1)}
db.execute("INSERT INTO libraries (libraryID,type,editable,filesEditable) VALUES (1,'user',1,1)")

keys = set()
def key():
    while True:
        k = "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
        if k not in keys:
            keys.add(k); return k
nid = [1]
def new_item(typ, when):
    iid = nid[0]; nid[0] += 1
    ts = (when + dt.timedelta(hours=8)).strftime("%Y-%m-%d %H:%M:%S")  # invented Pacific time, stored as UTC
    db.execute("INSERT INTO items (itemID,itemTypeID,dateAdded,dateModified,clientDateModified,libraryID,key) VALUES (?,?,?,?,?,1,?)",
               (iid, TYPE[typ], ts, ts, ts, key()))
    return iid
vals, cre = {}, {}
def setf(iid, f, v):
    if v not in vals:
        vals[v] = db.execute("INSERT INTO itemDataValues (value) VALUES (?)", (v,)).lastrowid
    db.execute("INSERT INTO itemData VALUES (?,?,?)", (iid, FIELD[f], vals[v]))
tagids = {}
def tag(iid, name):
    if name not in tagids:
        tagids[name] = db.execute("INSERT INTO tags (name) VALUES (?)", (name,)).lastrowid
    db.execute("INSERT OR IGNORE INTO itemTags VALUES (?,?,0)", (iid, tagids[name]))

# collections: the book and its chapters, plus two everyday ones
cols = {}
# the demo shows the chapter titles as printed in the book, not the working folder names
PRINTED = {"The Brains & Hearts that Build the World": "The Brains and Hearts That Build the World",
           "Breaking up with Brains in Jars": "Breaking Up with Brains in Jars",
           "Conflict-or-Coalitions?": "Conflict or Coalitions?",
           "Org-Understands-Itself": "Becoming an Organization That Wants to Understand Itself",
           "Fighting-Dirty-for-Good-Culture": "Fighting Dirty for Good Culture"}
def collection(name, parent=None):
    cols[name] = db.execute("INSERT INTO collections (collectionName,parentCollectionID,libraryID,key) VALUES (?,?,1,?)", (PRINTED.get(name, name), parent, key())).lastrowid
    return cols[name]
book = collection("The Psychology of Software Teams")
for name in sorted(chapters.values()):
    collection(name, book)
collection("To Read (lol)")
collection("Keynote slides")

# invented writing seasons for 2026: (chapter, months it was being worked on, share saved in 2026)
SEASONS = {
    "Breaking up with Brains in Jars": ([1, 2], .7),
    "The Performance Paradox": ([3], .7),
    "More Bands and Fewer Rockstars": ([4, 5], .7),
    "Org-Understands-Itself": ([6], .65),
    "Fighting-Dirty-for-Good-Culture": ([7, 8], .65),
    "The Brains & Hearts that Build the World": ([9], .8),
    "Intervention Science": ([9, 10], .8),
    "A New Science for Developer Problem Solving": ([10], .8),
    "Technical Identities": ([11], .8),
    "Conflict-or-Coalitions?": ([11], .25),
}
TAGS = {"Breaking up with Brains in Jars": "cognition", "The Performance Paradox": "performance",
        "More Bands and Fewer Rockstars": "collaboration", "Org-Understands-Itself": "measurement",
        "Fighting-Dirty-for-Good-Culture": "culture", "Conflict-or-Coalitions?": "belonging",
        "Intervention Science": "interventions", "Technical Identities": "identity",
        "The Brains & Hearts that Build the World": "developer experience",
        "A New Science for Developer Problem Solving": "problem solving"}
HOURS = [5, 6, 4, 2, 1, 1, 1, 2, 4, 8, 10, 9, 5, 6, 8, 7, 5, 4, 4, 5, 7, 8, 9, 7]
def when(year, months=None):
    m = random.choice(months) if months else random.randint(1, 12)
    return dt.datetime(year, m, random.randint(1, 28), random.choices(range(24), HOURS)[0], random.randint(0, 59), random.randint(0, 59))

ERAS = [(("cumulative culture", "culture"), [9, 10]), (("sense of belonging", "belonging"), [3, 4]),
        (("social identity", "identity"), [7, 8]), (("learning",), [5, 6]),
        (("software engineering", "software", "developer", "programmer", "engineering"), [1, 2])]
binge_day = dt.datetime(2026, 4, 22, 21, 0)  # invented: a big "More Bands" night
binge_left = 34
COLORS = ["#ffd400"] * 5 + ["#ff6666"] * 2 + ["#5fb236"] * 2 + ["#2ea8e5", "#a28ae5"]
FAVORITE = "wise psychological interventions"  # the invented most-highlighted paper
made = 0
for it in sorted(items, key=lambda x: x["id"]):
    ch = sorted(chapters[c] for c in it["cols"] if c in chapters)
    season = SEASONS.get(ch[0]) if ch else None
    # invented 2026 story: topic eras, one or two months each, keyed on the reference's real title
    tl = data[it["id"]]["title"].lower()
    era = next((months for keys, months in ERAS if any(k in tl for k in keys)), None)
    if era and random.random() < .88:
        t = when(2026, era)
    elif season and random.random() < season[1] * .7:
        if binge_left and ch[0] == "More Bands and Fewer Rockstars" and random.random() < .4:
            t = binge_day + dt.timedelta(minutes=random.randint(0, 190)); binge_left -= 1
        else:
            t = when(2026, season[0])
    else:
        t = when(random.choice([2024, 2025, 2025]))
    d = data[it["id"]]
    iid = new_item(it["type"], t); made += 1
    for f in FIELDS:
        if d.get(f):
            setf(iid, f, d[f])
    seen = set()
    for first, last, mode, ctype, order in creators.get(it["id"], []):
        first, last = (first or "").strip(), (last or "").strip()  # source data has stray spaces
        if not first and " " in last and mode == 1 and last.split()[-1][:1].isupper() and len(last.split()) <= 4:
            first, last, mode = " ".join(last.split()[:-1]), last.split()[-1], 0  # "Geoffrey L. Cohen" stored as one field
        if last == "Hicks" and first in ("Catherine", "Catherine M", "C"): first = "Catherine M."
        if last == "Walton" and first == "Gregory": first = "Gregory M."
        k = (first, last, mode)
        if k not in cre:
            cre[k] = db.execute("INSERT INTO creators (firstName,lastName,fieldMode) VALUES (?,?,?)", k).lastrowid
        if order in seen:
            continue
        seen.add(order)
        db.execute("INSERT INTO itemCreators VALUES (?,?,?,?)", (iid, cre[k], CT[ctype], order))
    filed = random.random() > .09  # invented: a few saves never got filed
    for name in (ch if filed else []):
        db.execute("INSERT OR IGNORE INTO collectionItems VALUES (?,?,0)", (cols[name], iid))
        if random.random() < .6:
            tag(iid, TAGS.get(name, "book"))
    if random.random() < .05: tag(iid, "must cite")
    if random.random() < .03: tag(iid, "footnote fight")
    if t.year == 2026 and random.random() < .1: tag(iid, "reader questions")
    if random.random() < .14: db.execute("INSERT OR IGNORE INTO collectionItems VALUES (?,?,0)", (cols["To Read (lol)"], iid))
    if t.year == 2026 and t.month >= 9 and random.random() < .2:
        db.execute("INSERT OR IGNORE INTO collectionItems VALUES (?,?,0)", (cols["Keynote slides"], iid))
    # invented reading behaviour
    if it["type"] in ("journalArticle", "book", "bookSection", "conferencePaper", "preprint") and random.random() < .8:
        aid = new_item("attachment", t + dt.timedelta(seconds=5))
        fav = FAVORITE in d["title"].lower()
        opened = fav or random.random() < .42
        lr = int((t + dt.timedelta(hours=8, days=random.randint(0, 40))).replace(tzinfo=dt.timezone.utc).timestamp()) if opened else None
        db.execute("INSERT INTO itemAttachments (itemID,parentItemID,linkMode,contentType,path,lastRead) VALUES (?,?,1,'application/pdf','storage:paper.pdf',?)", (aid, iid, lr))
        if random.random() < .85:  # invented page counts, as Zotero's full-text index would record them
            pg = random.randint(180, 420) if it["type"] == "book" else random.randint(8, 46)
            db.execute("INSERT INTO fulltextItems (itemID,indexedPages,totalPages,indexedChars,totalChars) VALUES (?,?,?,NULL,NULL)", (aid, pg, pg))
        if opened and (fav or random.random() < .55):
            n = 118 if fav else random.choice([1, 2, 3, 4, 6, 9, 14, 22, 31])
            for j in range(n):
                an = new_item("annotation", t + dt.timedelta(days=random.randint(0, 25), minutes=j))
                db.execute("INSERT INTO itemAnnotations (itemID,parentItemID,type,text,comment,color,pageLabel,sortIndex,position,isExternal) VALUES (?,?,1,NULL,NULL,?,?,?,'{}',0)",
                           (an, aid, random.choice(COLORS), str(j + 1), f"{j:05d}|000000|00000"))
    if random.random() < .07:
        n2 = new_item("note", t + dt.timedelta(minutes=20))
        db.execute("INSERT INTO itemNotes VALUES (?,?,'<p>note</p>','note')", (n2, iid))
db.commit()

# invented: settle the 2026 top authors in this order by moving references (with their files, notes and highlights) between 2025 and 2026
TARGET = [("Andrei", "Cimpian", 14), ("Thomas", "Zimmermann", 12), ("Catherine M.", "Hicks", 11), ("Sapna", "Cheryan", 10), ("Gregory M.", "Walton", 9)]
CAP = 8  # everyone else stays at or below this in 2026
def authors_of(iid):
    return {(f, l) for f, l in db.execute("SELECT c.firstName, c.lastName FROM itemCreators ic JOIN creators c USING(creatorID) WHERE ic.itemID=?", (iid,))}
def shift(iid, to_year):
    delta = int(to_year) - int(year_of(iid))  # move by whole years, so local month and day stay put
    kids = [iid] + [r[0] for r in db.execute("SELECT itemID FROM itemAttachments WHERE parentItemID=? UNION SELECT itemID FROM itemNotes WHERE parentItemID=?", (iid, iid))]
    kids += [r[0] for r in db.execute("SELECT itemID FROM itemAnnotations WHERE parentItemID IN (SELECT itemID FROM itemAttachments WHERE parentItemID=?)", (iid,))]
    for k in kids:
        m = f"{delta:+d} years"
        db.execute("UPDATE items SET dateAdded = datetime(dateAdded, ?), dateModified = datetime(dateModified, ?), clientDateModified = datetime(clientDateModified, ?) WHERE itemID=?", (m, m, m, k))
def year_of(iid): return db.execute("SELECT strftime('%Y', datetime(dateAdded, '-8 hours')) FROM items WHERE itemID=?", (iid,)).fetchone()[0]  # Pacific, as the dates were made
regular = [r[0] for r in db.execute("SELECT itemID FROM items i JOIN itemTypesCombined t USING(itemTypeID) WHERE t.typeName NOT IN ('attachment','note','annotation')")]
# invented: move a few long, dull titles out of 2026 so the 2026 "longest title" is a fun one
DULL = [r[0] for r in db.execute("""SELECT d.itemID FROM itemData d JOIN fieldsCombined f USING(fieldID) JOIN itemDataValues v USING(valueID)
        WHERE f.fieldName='title' AND (v.value LIKE 'SciELO Brazil%' OR v.value LIKE 'State responsiveness, collective efficacy%'
        OR v.value LIKE 'The role of error risk taking%' OR v.value LIKE 'Predicting knowledge workers%' OR v.value LIKE 'Handbook of Theories of Social Psychology%')""")]
targets = {(f, l): n for f, l, n in TARGET}
def counts26():
    c = {}
    for iid in regular:
        if year_of(iid) == "2026":
            for au in authors_of(iid): c[au] = c.get(au, 0) + 1
    return c
for iid in DULL:
    if year_of(iid) == "2026": shift(iid, 2025)
for _ in range(30):
    c, moved = counts26(), False
    for iid in regular:
        au, y = authors_of(iid), year_of(iid)
        mine, others = au & targets.keys(), au - targets.keys()
        if y == "2026":
            # out: someone else is over the cap, or every target on it is over quota; never take a target below quota
            if mine and any(c.get(x, 0) <= targets[x] for x in mine): continue
            if any(c.get(x, 0) > CAP for x in others) or (mine and all(c.get(x, 0) > targets[x] for x in mine)):
                shift(iid, 2025); moved = True
                for x in au: c[x] = c.get(x, 0) - 1
        elif y < "2026" and iid not in DULL and mine and all(c.get(x, 0) < targets[x] for x in mine) and all(c.get(x, 0) < CAP for x in others):
            shift(iid, 2026); moved = True
            for x in au: c[x] = c.get(x, 0) + 1
    if not moved: break
db.commit()
db.execute("VACUUM"); db.close()
print("wrote", OUT, made, "items", os.path.getsize(OUT), "bytes; binge left", binge_left)

# afterwards: one ghost collection for the drama card
import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "add_ghost.py"), OUT], check=True)
