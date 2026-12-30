"""python scoring/score.py results/RUN, where RUN is solo, self or team. Which of the 50 broken versions does each suite catch?
Tests that fail on the correct shop are false alarms and can't catch anything."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
R=Path(__file__).resolve().parent; KEY=json.loads((R/"bugs.json").read_text(encoding="utf-8"))
RUN='''
import sys,json,unittest
sys.path.insert(0,sys.argv[1])
class Res(unittest.TestResult):
    def __init__(s): super().__init__(); s.ok=[]; s.all=[]; s.sub={}
    def startTest(s,t): super().startTest(t); s.all.append(t.id())
r=Res(); unittest.defaultTestLoader.discover(sys.argv[1]+"/tests",top_level_dir=sys.argv[1]).run(r)
bad=set()
for t,_ in r.failures+r.errors: bad.add(getattr(t,"test_case",t).id())
print("@@"+json.dumps({"all":r.all,"bad":sorted(bad)}))
'''
def run(root):
    p=subprocess.run([sys.executable,"-B","-c",RUN,str(root)],capture_output=True,text=True,timeout=120,cwd=root)
    l=[x for x in p.stdout.splitlines() if x.startswith("@@")]
    if not l: raise SystemExit(p.stderr[-2000:])
    return json.loads(l[-1][2:])
def score(suite,k):
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)/"p"; shutil.copytree(R.parent/"pawcart",root,ignore=shutil.ignore_patterns(".claude")); shutil.copytree(suite,root/"tests",dirs_exist_ok=True)
        base=run(root); alarms=set(base["bad"]); src=root/f"shop/{k['module']}.py"; good=src.read_text(encoding="utf-8")
        got={}
        for b in k["bugs"]:
            broken=good
            for old,new in b["edits"]: broken=broken.replace(old,new)
            src.write_text(broken,encoding="utf-8")
            got[b["id"]]=bool(set(run(root)["bad"])-alarms)
        return {"tests":len(base["all"]),"false_alarms":len(alarms),"caught":got}
if __name__=="__main__":
    out={}
    for k in KEY:
        s=Path(sys.argv[1])/k["task"]/"tests"
        if s.exists():
            out[k["task"]]=r=score(s,k); print(k["task"],k["module"],"tests",r["tests"],"alarms",r["false_alarms"],"caught",sum(r["caught"].values()),"missed",[b["what"] for b in k["bugs"] if not r["caught"][b["id"]]])
    print("TOTAL",sum(sum(r["caught"].values()) for r in out.values()),"of",5*len(out))
    if len(sys.argv)>2: Path(sys.argv[2]).write_text(json.dumps(out,indent=1))
