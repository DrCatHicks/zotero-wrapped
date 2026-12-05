"""Build site/index.html from src/template.html with src/analyze.js inlined."""
import os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = open(os.path.join(root, "src", "template.html")).read()
a = open(os.path.join(root, "src", "analyze.js")).read()
open(os.path.join(root, "site", "index.html"), "w").write(t.replace("/*ANALYZE*/", a))
print("built site/index.html")
