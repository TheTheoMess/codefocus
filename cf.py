import ast, sys
from pathlib import Path
from itertools import islice
from collections import deque
#Path converts string path to Path object which deals with both / and \ 
callers = {} #callers[i] call i
callees = {} #callees[i] get called by i
def toflookup(name,filead):
    res = set() #use set() for empty set
    if nametof.get(name,False):
            for i in nametof[name]:
                if i.startswith(filead):
                    res.add(i)
    if len(res)<=3:
        return res
    else:
        return set()
def find_cnct(fnc): #fnc = fnc address 
    filead = fnc.split("::")[0]
    for node in ast.walk(fstash[fnc][0]):
        if isinstance(node,ast.Call):
            if isinstance(node.func,ast.Name):
                r = toflookup(node.func.id,filead)
                for j in r:
                    if j!=fnc:
                        callers.setdefault(j,set()).add(fnc)
                        callees.setdefault(fnc,set()).add(j)
            elif isinstance(node.func,ast.Attribute):
                curr = node.func
                names = []
                while isinstance(curr,ast.Attribute):
                    names.append(curr.attr)
                    curr = curr.value
                main = ast.unparse(curr)
                if (main=="self" or main=="cls") and len(names)==1:
                    clss = fstash[fnc][1]
                    lookfor = clss+"::"+names[0]
                    if fstash.get(lookfor,False) and lookfor!=fnc:
                        callers.setdefault(lookfor,set()).add(fnc)
                        callees.setdefault(fnc,set()).add(lookfor)
                else:
                    r = toflookup(names[0],filead)
                    for j in r:
                        if j!=fnc:
                            callers.setdefault(j,set()).add(fnc)
                            callees.setdefault(fnc,set()).add(j)
def f_trvrsl(node, prefix = "", clsname = ""):
    global fstash
    if node==None:
        return 
    elif isinstance(node, ast.ClassDef):
        prefix += "::" + node.name
        clsname = prefix
        fstash[prefix] = [node,None,[(node.lineno, node.end_lineno)]]
    elif isinstance(node, ast.ClassDef) or isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
        prefix += "::" + node.name
        if fstash.get(prefix,False):
            fstash[prefix][2].append((node.lineno,node.end_lineno))
        else:
            fstash[prefix] = [node,clsname,[(node.lineno,node.end_lineno)]] #a function class would have been better ig
            nametof.setdefault(node.name,[]).append(prefix)
        #c+=1
        # if isinstance(node,ast.FunctionDef) or isinstance(node,ast.AsyncFunctionDef):
        #     fstash[prefix].append(finf(node))
    for child in ast.iter_child_nodes(node):
        f_trvrsl(child,prefix,clsname)

def root_trvrsl(root, rprefix="."): #Path object, path w/ '/'
    if root==None:
        return
    for item in root.iterdir():
        if item.is_dir():
            root_trvrsl(item, rprefix + "/" + item.name)
        elif item.is_file() and item.suffix == ".py":
            prefix = rprefix + "/" + item.name
            try:
                tree = ast.parse(open(item,encoding="utf-8").read())
                f_trvrsl(tree, prefix)
            except UnicodeDecodeError:
                print(prefix, "skipped due to UnicodeDecodeError")
            except SyntaxError:
                print(prefix, "skipped due to SyntaxError")
r1 = sys.argv[1]
fstash = {} 
nametof = {} #all id of func given some name
root = Path(r1)
root_trvrsl(root)
for i in fstash:
    if(fstash[i][1]!=None):
        find_cnct(i)

def find_tokens(fnc):
    file_path = (root / Path(fnc.split("::")[0])).resolve()
    t = 0
    for a in fstash[fnc][2]:
        start = a[0]-1
        end = a[1]
        with open(file_path,"r",encoding="utf-8") as file:
            lines = list(islice(file,start,end))
        for line in lines:
            t+=len(line)
    return t//3.5 #this figure was given by gemini as an estimate after compiling various resources
def ctx_bfs(fnc,token_budget):
    dq = deque()
    dq.append(fnc)
    visited = set()
    visited.add(fnc)
    token_budget -= find_tokens(fnc)
    while dq and token_budget>0:
        el = dq.popleft()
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
        hold.sort()
        for k in hold:
            if(k[0]<=token_budget and k[1] not in visited):
                dq.append(k[1])
                visited.add(k[1])
                token_budget-=k[0]
            elif k[0]>token_budget:
                break
    return list(visited)

s = "./src/flask/app.py::Flask::wsgi_app"
print(ctx_bfs(s,100000))

