import sys, re, collections, pickle, formulas, numpy as np, time
path = sys.argv[1]; base = path.replace("\\","/").split("/")[-1]
t=time.time(); xlm = formulas.ExcelModel().loads(path).finish(); sol = xlm.calculate(); print("calc", round(time.time()-t), "s")
err = collections.defaultdict(list)
for k, v in sol.items():
    m = re.match(r"'\[.*?\](.*?)'!([A-Z]+\d+)$", k)
    if not m: continue
    try: val = v.value[0][0]
    except Exception: continue
    if isinstance(val, str) and val.startswith("#") or type(val).__name__ == "XlError":
        err[m.group(1)].append((m.group(2), str(val)))
for sh, l in err.items():
    c = collections.Counter(x[1] for x in l); print(sh, dict(c), [x[0] for x in l[:8]])
print("sheets with errors:", len(err))
