"""Build site/index.html from src/template.html with src/analyze.js and src/stopwords.csv inlined."""
import os, json
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = lambda name: open(os.path.join(root, "src", name), encoding="utf-8").read()
t = src("template.html") # more convenient for me, though
a = src("analyze.js")
s = src("stopwords.csv")
placeholder = "/*STOPWORDS_CSV*/null"
assert placeholder in a, "placeholder for the stopwords is missing in src/analyze.js" #whaky, but working
# as a JSON string, with "</" escaped so the CSV can never close the <script> tag
a = a.replace(placeholder, json.dumps(s).replace("</", "<\\/"))

open(os.path.join(root, "site", "index.html"), "w", encoding="utf-8").write(t.replace("/*ANALYZE*/", a)) # make it encoding-safe
print("built site/index.html")
