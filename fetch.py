"""Read only the three fields used in the historical replay."""
from pathlib import Path
import csv, hashlib, io, subprocess, zipfile

SHA='547e8bdb07961861d4bacabff74fd2dd7358c04d225b492b286c37920cb39921'
MEMBER='CCDB_Export_4_November_2022_through_August_2023.csv'

def download():
    path=Path('.cache/official.zip')
    if not path.exists():
        subprocess.run(['bash','source.sh'],check=True)
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=SHA:
            raise ValueError('CFPB archive mismatch. Review version before proceeding.')
    csv.field_size_limit(64*1024*1024)
    rows=[]
    with zipfile.ZipFile(path) as z, z.open(MEMBER) as data:
        reader=csv.reader(io.TextIOWrapper(data,encoding='utf-8-sig',newline=''))
        header=next(reader)
        a,b,c=[header.index(x) for x in ['Date received','Product','Consumer complaint narrative']]
        count=window=0
        for row in reader:
            count+=1
            if len(row)!=len(header):
                raise ValueError('Unexpected column count')
            d=row[a]
            if '2023-01-01'<=d<'2023-07-01':
                window+=1
                if row[b] and row[c]:
                    rows.append((d[:10],row[b],row[c]))
    print('Archive / window / eligible',count,window,len(rows),flush=True)
    return rows
