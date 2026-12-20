from model import *
import json, subprocess

a = np.load("data/result.npz")
series = []
for i, idx in enumerate(a["ids"]):
    end = a["times"][i]
    arr = a["hist"][: int(np.ceil(end * 8000)) : 3, i, :2]
    series.append(dict(d=caps[idx][0], end=end, pressure=a["pressures"][i], series=arr.tolist()))
Path("data/outlet.json").write_text(json.dumps(series))
ps = [subprocess.Popen(["node", "spray.cjs", str(i)]) for i in range(4)]
for p in ps:
    assert p.wait() == 0
