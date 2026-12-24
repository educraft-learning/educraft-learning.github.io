"""Single-writer local project history prototype."""
import json
import re
import os
import tempfile
from pathlib import Path
from artifact_store import ArtifactStore

class ProjectHistory:
    def __init__(self, root):
        self.root = Path(root)
        self.store = ArtifactStore(self.root / 'artifacts')
        self.index = self.root / 'projects'
        self.index.mkdir(exist_ok=True)

    def _path(self, project):
        if not re.fullmatch(r'[a-zA-Z0-9_-]{1,80}', project):
            raise ValueError('Invalid project identifier')
        return self.index / project

    def current(self, project):
        path = self._path(project)
        return path.read_text(encoding='ascii') if path.exists() else None

    def reopen(self, project):
        revision = self.current(project)
        if revision is None:
            raise KeyError(project)
        return json.loads(self.store.get(revision))

    def save(self, project, updates):
        path = self._path(project)
        previous = self.current(project)
        components = self.reopen(project)['components'] if previous else {}
        components.update({name: self.store.put(data) for name, data in updates.items()})
        if previous and components == self.reopen(project)['components']:
            return previous
        revision = self.store.save_manifest(components, previous)
        fd, tmp = tempfile.mkstemp(dir=self.index)
        try:
            with os.fdopen(fd, 'w', encoding='ascii') as out:
                out.write(revision)
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        return revision

    def projects(self):
        return sorted(p.name for p in self.index.iterdir() if re.fullmatch(r'[a-zA-Z0-9_-]{1,80}', p.name))

    def revisions(self, project):
        """Newest first."""
        found, revision = [], self.current(project)
        while revision:
            found.append(revision)
            revision = json.loads(self.store.get(revision))['previous']
        return found

    def delete(self, project):
        """Remove a project and every artifact that no other project still uses."""
        def used(name):
            keep = set()
            for revision in self.revisions(name):
                keep |= {revision, *json.loads(self.store.get(revision))['components'].values()}
            return keep
        doomed = used(project)
        for other in self.projects():
            if other != project:
                doomed -= used(other)
        self._path(project).unlink()
        for digest in doomed:
            (self.store.root / digest).unlink(missing_ok=True)
        return len(doomed)
