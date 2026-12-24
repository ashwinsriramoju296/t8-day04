import os, json, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PIECES = [("p1","p1_turbotriage"),("p2","p2_evidencegate"),("p3","p3_telcochurn")]
def run(key, name):
    r = subprocess.run([sys.executable, "proofs.py", key], cwd=HERE, capture_output=True, text=True)
    assert r.returncode==0, r.stderr
    assert os.path.isfile(os.path.join(HERE, "agent_log_%s.json"%name))
    d = json.load(open(os.path.join(HERE, "agent_log_%s.json"%name)))
    assert len(d["agents"])>=5
    for a in d["agents"]:
        assert a["status"]=="PASS"
    for a in d["agents"]:
        per = os.path.join(HERE, "logs", name, a["agent"].lower().replace("/","_").replace(" ","_")+".json")
        assert os.path.isfile(per), per
    return d
def test_all():
    for key,name in PIECES:
        d = run(key,name)
        print("OK", name, d["result"].get("headline"))
if __name__=="__main__":
    test_all()
    print("ALL TESTS PASSED")
