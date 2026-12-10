"""_index_links_check.py: does every link in THE INDEX open a page that exists in this repo?
Reads the-index.html (or the file given as the first argument), takes every href that points into this site
(https://davidwise01.github.io/ud0/... or a relative link), resolves '..' and drops '#...' and '?...', and
checks the result against the repo's file list from `git ls-tree` (names only, so nothing is downloaded,
even in a sparse or partial clone). Links to other repos are counted, not checked.
Exit 0 = every site link resolves; exit 1 = it prints each one that doesn't."""
import os, posixpath, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://davidwise01.github.io/ud0/"
page = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "the-index.html")
files = set(subprocess.run(["git", "-C", HERE, "ls-tree", "-r", "--name-only", "HEAD"],
                           capture_output=True, text=True, check=True).stdout.split("\n")) - {""}
hrefs = re.findall(r'<a [^>]*href="([^"]+)"', open(page, encoding="utf-8").read())
site = other = 0; bad = []
for h in hrefs:
    if h.startswith(SITE): p = h[len(SITE):]
    elif re.match(r"^[a-z]+:", h): other += 1; continue
    else: p = h
    p = p.split("#")[0].split("?")[0]
    site += 1
    if p == "" : p = "index.html"
    elif p.endswith("/"): p += "index.html"
    q = posixpath.normpath(p)
    if q.startswith("..") or q not in files: bad.append((h, q))
for h, q in bad: print(f"unresolved: {h}  ->  {q}")
print(f"links: {len(hrefs)} total, {site} into this site, {other} elsewhere (not checked); unresolved {len(bad)}")
sys.exit(1 if bad else 0)
