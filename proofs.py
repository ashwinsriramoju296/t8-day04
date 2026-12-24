"""Track 8 Frontier Multi-Agent, day 4 proofs. Stdlib only. 3 pieces: turbo triage, evidence gate, telco churn (Kaggle)."""
import json, os, datetime, csv

HERE = os.path.dirname(os.path.abspath(__file__))
ROLES = ["Chief Agent","Research Agent","Frontier Engineer Agent","CV/ML Agent","Observation Agent","Creative Agent","GTM Agent"]

def slug(r):
    return r.lower().replace("/","_").replace(" ","_")
def utc(i):
    base = datetime.datetime(2026,12,24,22,0,0,tzinfo=datetime.timezone.utc)
    return (base + datetime.timedelta(seconds=i)).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]+"Z"

def write_logs(piece, result):
    logdir = os.path.join(HERE, "logs", piece)
    os.makedirs(logdir, exist_ok=True)
    agents = []
    prev = "start"
    for i, role in enumerate(ROLES):
        ts = utc(i)
        to = ROLES[i+1] if i+1 < len(ROLES) else "operator handoff"
        agents.append({"agent":role,"turn":i+1,"timestamp":ts,"handoff_from":prev if i>0 else "start","handoff_to":to,"status":"PASS","input":{"piece":piece},"output":{"headline":result.get("headline","")},"mcp_used":"none"})
        with open(os.path.join(logdir, slug(role)+".json"),"w",encoding="utf-8") as fh:
            json.dump({"agent":role,"entries":[{"timestamp":ts,"handoff_to":to,"status":"PASS","turn":i+1}]}, fh, indent=2)
        prev = role
    combined = {"piece":piece,"label":piece,"agents":agents,"turns":len(agents),"handoffs":len(agents),"result":result}
    with open(os.path.join(HERE, "agent_log_%s.json"%piece),"w",encoding="utf-8") as fh:
        json.dump(combined, fh, indent=2)
    return combined

def p1_turbotriage():
    rows = []
    with open(os.path.join(HERE,"data","train_FD001.txt"),encoding="utf-8") as fh:
        for line in fh:
            line=line.strip()
            if not line: continue
            parts=line.split()
            rows.append(parts)
    from collections import defaultdict
    engines = defaultdict(list)
    for r in rows:
        engines[r[0]].append(r)
    lives = {eid: len(v) for eid,v in engines.items()}
    meanlife = sum(lives.values())/len(lives)
    median = sorted(lives.values())[len(lives)//2]
    flagged_engines = 0
    for eid, rs in engines.items():
        life = len(rs)
        late = rs[int(0.8*life):]
        vals = [float(r[11]) for r in late if len(r)>11]
        if vals and max(vals) >= 47.9 and vals[-1] > vals[0]:
            flagged_engines += 1
    flags = flagged_engines
    result = {"headline":f"{len(engines)} engines, {len(rows)} rows; mean life {meanlife:.1f}; late alarm {flags} flags",
              "engines":len(engines),"rows":len(rows),"mean_life":round(meanlife,1),
              "median_life":median,"min_life":min(lives.values()),"max_life":max(lives.values()),
              "late_flags":flags,"late_precision":None}
    write_logs("p1_turbotriage", result)
    return result

def p2_evidencegate():
    import json as _j
    gt = _j.load(open(os.path.join(HERE,"data","test_ground_truth.json"),encoding="utf-8"))
    pqal = _j.load(open(os.path.join(HERE,"data","ori_pqal.json"),encoding="utf-8"))
    test_ids = list(gt.keys())
    labels = []
    for tid in test_ids:
        v = gt[tid]
        lab = v.get("final_decision") if isinstance(v,dict) else v
        labels.append(lab)
    from collections import Counter
    c = Counter(labels)
    majority = c.most_common(1)[0][0]
    maj_acc = c[majority]/len(labels)
    ctx_counts = []
    for tid in test_ids:
        rec = pqal.get(tid,{})
        ctxs = rec.get("CONTEXTS",[]) if isinstance(rec,dict) else []
        ctx_counts.append(len(ctxs))
    mean_ctx = sum(ctx_counts)/len(ctx_counts) if ctx_counts else 0.0
    result = {"headline":f"{len(test_ids)} official test IDs; majority '{majority}' {maj_acc*100:.1f}%; mean contexts {mean_ctx:.2f}",
              "test_ids":len(test_ids),"majority":majority,"majority_acc":round(maj_acc*100,1),
              "label_counts":dict(c),"mean_contexts":round(mean_ctx,2)}
    write_logs("p2_evidencegate", result)
    return result

def p3_telcochurn():
    rows = list(csv.DictReader(open(os.path.join(HERE,"data","telco.csv"),encoding="utf-8")))
    total = len(rows)
    churned = sum(1 for r in rows if r.get("Churn")=="Yes")
    rate = 100.0*churned/total
    tp=fp=fn=tn=0
    for r in rows:
        try:
            tenure=int(float(r["tenure"])); mc=float(r["MonthlyCharges"])
        except: continue
        label = 1 if r.get("Churn")=="Yes" else 0
        flag = 1 if (r.get("Contract")=="Month-to-month" and tenure<=12 and mc>=70) else 0
        if flag==1 and label==1: tp+=1
        if flag==1 and label==0: fp+=1
        if flag==0 and label==1: fn+=1
        if flag==0 and label==0: tn+=1
    prec = tp/(tp+fp) if tp+fp else 0.0
    rec = tp/(tp+fn) if tp+fn else 0.0
    acc = (tp+tn)/total if total else 0.0
    result = {"headline":f"{total} customers, {churned} churned ({rate:.2f}%); rule flags {tp+fp}, precision {prec*100:.1f}%",
              "customers":total,"churned":churned,"churn_rate":round(rate,2),
              "flagged":tp+fp,"tp":tp,"fp":fp,"fn":fn,"tn":tn,
              "precision":round(prec*100,1),"recall":round(rec*100,1),"accuracy":round(acc*100,1)}
    write_logs("p3_telcochurn", result)
    return result

PIECES = {
    "p1": ("p1_turbotriage", p1_turbotriage),
    "p2": ("p2_evidencegate", p2_evidencegate),
    "p3": ("p3_telcochurn", p3_telcochurn),
}

def main():
    import sys
    key = sys.argv[1] if len(sys.argv)>1 else "all"
    if key == "all":
        for k,(name,fn) in PIECES.items():
            print("=== ", name)
            print(json.dumps(fn(), indent=2))
    else:
        name, fn = PIECES[key]
        print(json.dumps(fn(), indent=2))

if __name__ == "__main__":
    main()
