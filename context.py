import json
from pathlib import Path
from itertools import islice
from collections import deque
from subp import get_fnc
callers={}
callees={}
fstash={}
root = None
lines = {}
def append_context(fnc: str|tuple):
    global root
    global lines
    with open("context.md","a",encoding="utf-8") as file:
        file.write(f"### `{fnc}`\n```python\n")
        file.writelines(lines[fnc])
        file.write("\n```\n\n")
def find_tokens(fnc: str|tuple):
    global root
    global fstash
    global lines
    if root == None:
        root = Path()
    lines[fnc] = []
    t = 0
    if isinstance(fnc,str):
        file_path = (root / Path(fnc.split("::")[0])).resolve()
        for a in fstash[fnc][1]:
            start = a[0]-1
            end = a[1]
            with open(file_path,"r",encoding="utf-8") as file:
                lines[fnc].extend(list(islice(file,start,end)))
    else:
        file_path = (root / Path(fnc[0])).resolve()
        with open(file_path,"r",encoding="utf-8") as file:
            if fnc[1][0]==0:
                start = 0
            else:
                start = fnc[1][0]-1
            end = fnc[1][1]
            lines[fnc].extend(list(islice(file,start,end)))
    for i in lines[fnc]:
        t += len(i)
    return int(t/4) #this figure was given by gemini as an estimate after compiling various resources

def ctx_bfs(flist,token_budget):
    global callers
    global callees
    dq = deque()
    visited = set()
    for i in flist:
        dq.append(i)
        visited.add(i)
        token_budget -= find_tokens(i)
        append_context(i)
    while dq and token_budget>0:
        el = dq.popleft()
        if isinstance(el,tuple):
            continue
        hold = []
        if callers.get(el,False):
            for i in callers[el]:
                if i not in visited:
                    req = find_tokens(i)
                    hold.append((req,i))
        if callees.get(el,False):
            for j in callees[el]:
                if j not in visited:
                    req = find_tokens(j)
                    hold.append((req,j))
        hold.sort(key=lambda x:x[0])
        for k in hold:
            if(k[0]<=token_budget and k[1] not in visited):
                dq.append(k[1])
                visited.add(k[1])
                token_budget-=k[0]
                append_context(k[1])
            elif k[0]>token_budget:
                break
    return list(visited)

def init_context(repo_path,token_budget, f_id = ""):
    global callers
    global callees
    global fstash
    global lines
    global root
    callers, callees, fstash, lines = {},{},{},{}
    root = Path(repo_path)
    with open("callers.json","r") as f:
        callers = json.load(f)
    with open("callees.json","r") as f:
        callees = json.load(f)
    with open("fstash.json","r") as f:
        fstash = json.load(f)
    with open("context.md","w",encoding="utf-8") as file:
        file.write("# CodeFocus Context\n\n")
    # git diff then isolate function call ctx_bfs and convert this to context
    if f_id == "":
        flist = get_fnc(repo_path)
    else:
        flist = [f_id]
    ctx_bfs(flist,token_budget)
    