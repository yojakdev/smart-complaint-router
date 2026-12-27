from pathlib import Path
import hashlib, subprocess
import pyarrow.parquet as pq

def download():
    path=Path('.cache/source.parquet')
    if not path.exists():
        subprocess.run(['bash','mirror.sh'],check=True)
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!='bad016db2efa6569a4b2f841b37f89d223eb6105ee98919bcdbc0f2a1e0a1857':
            raise ValueError('Archive mismatch. Run bash mirror.sh again.')
    table=pq.read_table(path,columns=['Date received','Product','Consumer complaint narrative'],
        filters=[('Date received','>=','2023-01-01'),('Date received','<','2023-07-01')])
    return [(d[:10],y,t) for d,y,t in zip(*table.to_pydict().values()) if t and y]
