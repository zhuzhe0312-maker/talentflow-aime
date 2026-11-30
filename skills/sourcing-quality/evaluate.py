"""Evaluate a fixed labeled sample; no external dependencies or candidate PII."""
import json
import sys

def evaluate(rows, field):
    seen = set()
    tp = fp = fn = tn = unknown = 0
    for row in rows:
        key = row["id"]
        if key in seen:
            raise ValueError("duplicate id")
        seen.add(key)
        truth, pred = row["label"], row[field]
        if truth is not None and type(truth) is not bool:
            raise ValueError("label must be boolean or null")
        if type(pred) is not bool:
            raise ValueError("prediction must be boolean")
        if truth is None:
            unknown += 1
        elif truth and pred:
            tp += 1
        elif pred:
            fp += 1
        elif truth:
            fn += 1
        else:
            tn += 1
    def ratio(a,b):
        return a/b if b else None
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,unknown=unknown,
                precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),
                f1=ratio(2*tp,2*tp+fp+fn),label_coverage=ratio(len(rows)-unknown,len(rows)))

if __name__ == "__main__":
    with open(sys.argv[1],encoding="utf-8") as f:
        rows=json.load(f)
    if any(r["recommended"] and not r["retrieved"] for r in rows):
        raise ValueError("recommendation requires retrieval")
    print(json.dumps({k:evaluate(rows,k) for k in ("retrieved","recommended")},indent=2))
