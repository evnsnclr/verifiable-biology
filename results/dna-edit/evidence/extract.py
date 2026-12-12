"""Extract the source files from the standalone note to a new directory."""
import sys, re
from pathlib import Path
from hashlib import sha256
note = Path(sys.argv[1]).read_text(encoding='utf-8')
dest = Path(sys.argv[2])
files = re.findall(r'^### File `([a-z_]+\.(?:py|cpp))`\n\nSHA-256 `([0-9a-f]{64})`\n\n```(?:python|cpp)\n(.*?)^```$', note, re.M | re.S)
if len(files)!=10 or len({n for n,_,_ in files})!=10:
    raise ValueError('Expected ten different sources')
dest.mkdir(exist_ok=False)
for name, digest, body in files:
    data=body.encode('utf-8')
    if sha256(data).hexdigest()!=digest:
        raise ValueError(name)
    (dest/name).write_bytes(data)
print('Verified and extracted ten source files.')
