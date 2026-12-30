import subprocess
import json
def get_diff(abs_path):
    s1 = subprocess.run(["git","-C", abs_path, "diff","--relative","HEAD","-U0"],capture_output=True,text=True, encoding="utf-8")
    raw_str = s1.stdout
    res = {}
    vec = raw_str.splitlines()
    switch = 0
    addr = ""
    for i in range(0, len(vec)):
        if vec[i][0:13]=="+++ /dev/null":
            switch = 1
        elif vec[i][0:5]=="+++ b":
            if(vec[i].rstrip().endswith(".py")):
                switch = 0
                addr = "."+vec[i].rstrip()[5:]
                res[addr] = set()
            else:
                switch = 1
        elif vec[i][0:3]=="@@ " and switch==0:
            j = vec[i].split(" ")
            k = j[2][1:len(j[2])].split(",")
            if (len(k)==1):
                res[addr].add((int(k[0]),int(k[0])))
            else:
                if k[1]=="0":
                    res[addr].add((int(k[0]),int(k[0])))
                else:
                    res[addr].add((int(k[0]),int(k[0])+int(k[1])-1))
    return res
def get_fnc(abs_path):
    res= get_diff(abs_path)
    fset = set()
    with open("fstash.json","r",encoding="utf-8") as f:
        fstash = json.load(f)
    for i in fstash: # i is a candidate function
        j = i.split("::")[0] # j is the file i is in
        if j in res and fstash[i][0]!=None:
            for a in fstash[i][1]:
                temp = set()
                for b in res[j]:
                    if a[0]<=b[0]:
                        if a[1]>=b[1] and b[1]>=a[0]:
                            fset.add(i)
                        elif a[1]<b[1] and a[1]>=b[0]:
                            fset.add(i)
                            temp.add((a[1]+1,b[1]))
                        else:
                            temp.add(b)
                    else:
                        if a[1]>=b[1] and b[1]>=a[0]:
                            fset.add(i)
                            temp.add((b[0],a[0]-1))
                        elif a[1]<b[1] and a[1]>=b[0]:
                            fset.add(i)
                            temp.update({(b[0],a[0]-1),(a[1]+1,b[1])})
                        else:
                            temp.add(b)
                res[j] = temp
    for p in res:
        for q in res[p]:
            if(q[1]>=q[0]):
                fset.add((p,(q[0],q[1])))
    return list(fset)
if __name__ == "__main__":    
    print(get_fnc("D:/projects/codefocus"))