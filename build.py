from pathlib import Path
import json
s=Path("template.html").read_text()
data=Path("dataset.json").read_text()
# Prevent data text from closing the script tag.
data=data.replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
assert s.count("__DATA__")==1
Path("index.html").write_text(s.replace("__DATA__",data))
print("index.html", Path("index.html").stat().st_size,"bytes")
