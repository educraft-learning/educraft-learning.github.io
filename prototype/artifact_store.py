"""Local immutable artifact storage; no cross-user sharing."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

class ArtifactStore:
    def __init__(self, root):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def put(self, data: bytes):
        digest = hashlib.sha256(data).hexdigest()
        path = self.root / digest
        if path.exists():
            self.get(digest)
        else:
            handle, name = tempfile.mkstemp(dir=self.root)
            with os.fdopen(handle, 'wb') as out:
                out.write(data)
            os.replace(name, path)
        return digest

    def get(self, digest):
        if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
            raise ValueError('Invalid artifact identifier')
        data = (self.root / digest).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError('Artifact integrity failure')
        return data

    def save_manifest(self, components, previous=None):
        for digest in components.values():
            self.get(digest)
        if previous is not None:
            self.get(previous)
        return self.put(json.dumps({'schema': 1, 'components': components,
                                    'previous': previous},
                                   sort_keys=True).encode('utf-8'))
