"""Acquire pinned public reference CSVs privately; never redistributes them."""
import hashlib
import json
import urllib.request
from study.contracts import ROOT, SOURCE_COMMIT

if __name__=='__main__':
    manifest=json.loads((ROOT/'inputs/cohort-manifest.json').read_text())
    sources={r['source_file']:r['source_file_sha256'] for r in manifest}
    for name,expected in sources.items():
        path=ROOT/'sources/upstream'/name
        if path.exists():data=path.read_bytes()
        else:
            url=f'https://raw.githubusercontent.com/AnanyaRahaman/LLMs_SQL_Understanding/{SOURCE_COMMIT}/{name}'
            with urllib.request.urlopen(url,timeout=60) as response:data=response.read()
        assert hashlib.sha256(data).hexdigest()==expected,name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    print(f'Acquired and hash-checked {len(sources)} pinned files into ignored sources/')
