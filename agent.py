from agent_core import Tool, execute, tokens, require_rows, number
from pathlib import Path
import argparse, json


from datetime import date
def parse(s):
    rows=s["input"]["lines"];out=[];seen=set()
    for line in rows:
        if not line.startswith("ACTION|"):continue
        p=line.split("|",3)
        if len(p)!=4:raise ValueError("ACTION lines require owner, date, task")
        _,owner,deadline,task=p;k=(owner,deadline,task)
        if k not in seen:out.append({"owner":owner,"due":deadline,"task":task});seen.add(k)
    return out
def validate(s):
    out=[]
    for task in s["parse"]:
        flags=[]
        if not task["owner"]:flags.append("missing owner")
        try:date.fromisoformat(task["due"])
        except ValueError:flags.append("date needs clarification")
        if not task["task"]:flags.append("missing task")
        out.append(dict(task,flags=flags))
    return out
def plan(s):
    rows=s["validate"];return {"ready":sorted([r for r in rows if not r["flags"]],key=lambda x:x["due"]),"clarify":[r for r in rows if r["flags"]],"calendar_events_created":0}
TOOLS=[Tool("parse","Extract and deduplicate actions",("input",),parse),Tool("validate","Validate owners and dates",("parse",),validate),Tool("plan","Build review queue",("validate",),plan)]

GOAL='Extract explicitly structured action items, detect owners/deadlines, and prepare a review queue.'

ROOT=Path(__file__).resolve().parent
DEMO=json.loads((ROOT/"demo.json").read_text())
def run(case=DEMO,model=None,budget=12,planner=None):
    return execute(case,TOOLS,GOAL,model,budget,planner)
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=GOAL)
    parser.add_argument("--input",type=Path)
    parser.add_argument("--model",help="Optional installed local Ollama model; no cloud calls")
    parser.add_argument("--budget",type=int,default=12)
    parser.add_argument("--out",type=Path,default=Path("output/result.json"))
    args=parser.parse_args()
    result=run(json.loads(args.input.read_text()) if args.input else DEMO,args.model,args.budget)
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    print(result["status"],"—",len(result["trace"]),"tool calls")
    raise SystemExit(0 if result["status"]=="complete" else 1)
