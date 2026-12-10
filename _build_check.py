"""_build_check.py: rebuild in a scratch folder and compare with the live pages before trusting a rebuild.
Copies build.py and its inputs into a temp folder, runs it there (nothing in the repo is touched),
then compares index.html, keepers.html, corpus.json and every keeper page in d/ with the committed copies, ignoring only the
'built YYYY-MM-DD' stamp. Exit 0 = a rebuild would change nothing else; exit 1 = it would, and the
differences are printed. Run before running build.py for real."""
import difflib, glob, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
INPUTS = ["build.py", "the-index.html", "toddler.json", "dlw-chain.json", "witness.png", "ada-portrait.jpg"] + \
         [os.path.basename(p) for p in glob.glob(os.path.join(HERE, "*-medallion.png"))]
OUTPUTS = ["index.html", "keepers.html", "corpus.json"]
STAMP = re.compile(r"built \d{4}-\d\d-\d\d")
tmp = tempfile.mkdtemp(prefix="ud0build_")
for f in INPUTS:
    if os.path.exists(os.path.join(HERE, f)): shutil.copy(os.path.join(HERE, f), tmp)
    else: print(f"missing input: {f} (the comparison will not be trustworthy)")
r = subprocess.run([sys.executable, "-I", "build.py"], cwd=tmp, capture_output=True, text=True)
if r.returncode: sys.exit(f"build.py failed in the scratch folder:\n{r.stdout[-800:]}{r.stderr[-800:]}")
bad = 0
live_d = {f for f in os.listdir(os.path.join(HERE, "d")) if f.endswith(".html")} if os.path.isdir(os.path.join(HERE, "d")) else set()
built_d = {f for f in os.listdir(os.path.join(tmp, "d")) if f.endswith(".html")}
for f in sorted(live_d - built_d): print(f"d/{f}: live page the build does not write (orphan)"); bad += 1
for f in sorted(built_d - live_d): print(f"d/{f}: built page with no live copy"); bad += 1
OUTPUTS += ["d/" + f for f in sorted(live_d & built_d)]
same = 0
for f in OUTPUTS:
    a = STAMP.sub("built ~", open(os.path.join(tmp, f), encoding="utf-8").read()).replace(">", ">\n").splitlines()
    b = STAMP.sub("built ~", open(os.path.join(HERE, f), encoding="utf-8").read()).replace(">", ">\n").splitlines()
    d = [l for l in difflib.unified_diff(b, a, f"live/{f}", f"rebuilt/{f}", lineterm="", n=0)]
    if not d: same += 1
    if d or not f.startswith("d/"): print(f"{f}: {'same' if not d else str(sum(1 for l in d if l[:1] in '+-' and l[:3] not in ('+++','---'))) + ' lines differ'}")
    for l in d[:40]: print("   " + l[:200])
    bad += bool(d)
print(f"keeper pages: {len(live_d)} live, {len(built_d)} built; {same} of {len(OUTPUTS)} outputs match")
shutil.rmtree(tmp)
sys.exit(1 if bad else 0)
