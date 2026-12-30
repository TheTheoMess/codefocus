import ast, json 
from pathlib import Path
#Path converts string path to Path object which deals with both / and \ 
fstash = {} 
nametof = {} #all id of func given some name
callers = {} #callers[i] call i
callees = {} #callees[i] get called by i
skip = {".git",".venv","__pycache__","venv","node_modules"}
def toflookup(name,filead):
    global nametof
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
    global fstash
    global callers
    global callees
    filead = fnc.split("::")[0]
    for i in fstash[fnc][0]:
        for node in ast.walk(i):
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
    global nametof
    if node==None:
        return 
    elif isinstance(node, ast.ClassDef):
        prefix += "::" + node.name
        clsname = prefix
        fstash[prefix] = [[node],None,[(node.lineno, node.end_lineno)]]
    elif isinstance(node, ast.ClassDef) or isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
        prefix += "::" + node.name
        start = node.lineno
        if node.end_lineno==None:
            end = 0
        else:
            end = node.end_lineno
        for i in node.decorator_list:
            start = min(start,i.lineno)
            if i.end_lineno!=None:
                end = max(end,i.end_lineno)
        if fstash.get(prefix,False):
            fstash[prefix][0].append(node)
            fstash[prefix][2].append((start,end))
        else:
            fstash[prefix] = [[node],clsname,[(start,end)]] #a function class would have been better ig
            nametof.setdefault(node.name,[]).append(prefix)
    for child in ast.iter_child_nodes(node):
        f_trvrsl(child,prefix,clsname)

def root_trvrsl(root, rprefix="."): #Path object, path w/ '/'
    global skip
    if root==None:
        return
    for item in root.iterdir():
        if item.is_dir() and not item.name in skip:
            root_trvrsl(item, rprefix + "/" + item.name)
        elif item.is_file() and item.suffix == ".py" and not item.name in skip:
            prefix = rprefix + "/" + item.name
            try:
                tree = ast.parse(open(item,encoding="utf-8").read())
                f_trvrsl(tree, prefix)
            except UnicodeDecodeError:
                print(prefix, "skipped due to UnicodeDecodeError")
            except SyntaxError:
                print(prefix, "skipped due to SyntaxError") 

def build_graph(repo_path):
    global fstash
    global callers
    global callees
    global nametof
    fstash = {}
    callers = {}
    callees = {}
    nametof = {}
    root = Path(repo_path)
    root_trvrsl(root)
    for i in fstash:
        if(fstash[i][1]!=None):
            find_cnct(i)
    with open("callers.json", "w") as f:
        json.dump({k:sorted(v) for k,v in callers.items()},f,indent = 2)
    with open("callees.json", "w") as f:
        json.dump({k:sorted(v) for k,v in callees.items()},f, indent=2)
    with open("fstash.json","w") as f:
        json.dump({k:[v[1],v[2]] for k,v in fstash.items()},f,indent=2)
    with open("nametof.json","w") as f:
        json.dump(nametof,f,indent=2)