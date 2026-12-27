"""Compare frozen mirror to the official export without emitting row fingerprints."""
from collections import Counter
from pathlib import Path
import hashlib,json
import fetch,mirror_fetch
from router import split

def snapshot(reader):
    rows=reader()
    eligible=Counter(hashlib.sha256(json.dumps(row).encode()).digest() for row in rows)
    parts=split(rows)
    del rows
    digest=hashlib.sha256(json.dumps(parts).encode()).hexdigest()
    cleaned=[Counter(hashlib.sha256(json.dumps(row).encode()).digest() for row in p) for p in parts]
    return digest,[eligible]+cleaned

def compare():
    md,m=snapshot(mirror_fetch.download)
    assert md==json.loads(Path('mirror.json').read_text())['digest']
    od,o=snapshot(fetch.download)
    if Path('metrics.json').exists():
        assert od==json.loads(Path('metrics.json').read_text())['digest']
    counts={}
    for name,x,y in zip(['eligible','train','validation','test'],m,o):
        counts[name]=dict(mirror=x.total(),official=y.total(),common=(x&y).total(),
                          mirror_only=(x-y).total(),official_only=(y-x).total())
    print(counts)
    Path('comparison.json').write_text(json.dumps(dict(counts=counts,official_digest=od,mirror_digest=md),indent=2))

if __name__=='__main__':
    compare()
