import argparse
from pathlib import Path

from . import ROOT, site
from .server import serve


def setup():
    import hashlib
    from urllib.request import urlretrieve

    from narrator import MODEL_FILES
    folder = ROOT / "private" / "voice-models"
    folder.mkdir(parents=True, exist_ok=True)
    for name, expected in MODEL_FILES.items():
        target = folder / name
        if not target.exists():
            print(f"Downloading {name} ...")
            urlretrieve(f"https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{name}", target)
        if hashlib.sha256(target.read_bytes()).hexdigest() != expected:
            target.unlink()
            raise SystemExit(f"{name} did not match its checksum and was removed. Try again.")
    print("Voice files are ready.")


def main():
    p = argparse.ArgumentParser(prog="python -m app", description="EduCraft studio and site builder")
    p.add_argument("--data", type=Path, default=ROOT / "private" / "studio", help="where lessons are kept")
    commands = p.add_subparsers(dest="command", required=True)
    run = commands.add_parser("studio", help="create lessons on this computer")
    run.add_argument("--port", type=int, default=8017)
    out = commands.add_parser("export", help="write the learner site for any static host")
    out.add_argument("folder", type=Path)
    out.add_argument("--demos-only", action="store_true")
    commands.add_parser("setup", help="download Shosho's voice files once (about 120 MB)")
    args = p.parse_args()
    if args.command == "setup":
        return setup()
    if args.command == "studio":
        return serve(args.data, args.port)
    from project_history import ProjectHistory
    library = args.data / "library"
    history = ProjectHistory(library) if library.exists() and not args.demos_only else None
    files = site.collect(history, "web")
    files["educraft-offline.zip"] = site.as_zip(history)
    for name, data in files.items():
        target = args.folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    print(f"Wrote {len(files)} files to {args.folder}")


if __name__ == "__main__":
    main()
