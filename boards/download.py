#!/usr/bin/env python3
"""Public source retrieval. No account or remote changes."""
from pathlib import Path
import hashlib, datetime, json, urllib.request, sys, time
links={
"task.json":"https://openml.org/api/v1/json/task/49",
"dataset.json":"https://openml.org/api/v1/json/data/50",
"features.json":"https://openml.org/api/v1/json/data/features/50",
"board.arff":"https://openml.org/data/v1/download/50/tic-tac-toe.arff",
"folds.arff":"https://openml.org/api_splits/get/49/Task_49_splits.arff",
"uci.zip":"https://archive.ics.uci.edu/static/public/101/tic+tac+toe+endgame.zip",
"uci.json":"https://archive.ics.uci.edu/api/dataset?id=101"
}
def main():
    path=Path(sys.argv[1])
    path.mkdir(parents=True,exist_ok=True)
    for f,u in links.items():
        dest=path/f
        receipt=path/(f+".receipt")
        if dest.exists():
            if hashlib.sha256(dest.read_bytes()).hexdigest()!=json.loads(receipt.read_text())["sha256"]:
                raise RuntimeError(f"Corrupt {f}")
            continue
        request=urllib.request.Request(u,headers={"User-Agent":"EndgameEval/1.0 public academic replication"})
        for n in range(3):
            try:
                with urllib.request.urlopen(request,timeout=18) as resp:
                    raw=resp.read(524288)
                    assert len(raw)<524288 and resp.status==200
                    if f.endswith('json'):json.loads(raw)
                    elif f.endswith('.arff'):assert b'@data' in raw
                    else:assert raw[:2]==b'PK'
                    meta=dict(url=u,status=resp.status,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),
                              utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
                    break
            except Exception as e:
                if n==2:raise
                print(f,n,e,flush=True)
                time.sleep(1+n)
        with receipt.open('x') as out:
            json.dump(meta,out,indent=2)
            out.write('\n')
        with dest.open('xb') as out:
            out.write(raw)
        print(f,meta['sha256'],len(raw),flush=True)
if __name__=='__main__':main()
