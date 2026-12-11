"""Build site/index.html from src/template.html, with src/analyze.js and its CSV word lists inlined."""
import os, json

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = lambda name: open(os.path.join(root, "src", name), encoding="utf-8").read()
t = src("template.html")
a = src("analyze.js")
# each CSV goes in as a JSON string, with "</" escaped so it can never close the <script> tag
CSVS = [
    ("/*STOPWORDS_CSV*/null", "stopwords.csv"),
    ("/*CONNECTORS_CSV*/null", "connectors.csv"),
    ("/*GENERIC_CSV*/null", "generics.csv"),
]
for placeholder, name in CSVS:
    assert placeholder in a, f"placeholder {placeholder} is missing in src/analyze.js"
    a = a.replace(placeholder, json.dumps(src(name)).replace("</", "<\\/"))

assert "/*ANALYZE*/" in t, "placeholder /*ANALYZE*/ is missing in src/template.html"
with open(os.path.join(root, "site", "index.html"), "w", encoding="utf-8") as f:
    f.write(t.replace("/*ANALYZE*/", a))
print("built site/index.html")
