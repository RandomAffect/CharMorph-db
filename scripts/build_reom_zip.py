#!/usr/bin/env python3
"""Build the Reom install archive from a CharMorph-db commit."""

import argparse
from pathlib import Path, PurePosixPath
import re
from shutil import copyfileobj
import stat
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import zipfile


REPO = Path(__file__).resolve().parents[1]
SOURCE = PurePosixPath("characters/reom")
REQUIRED_FILES = {
    "char.blend",
    "config.yaml",
    "eyebrows.blend",
    "morphs/L1/Default.npy",
    "rigs.blend",
}
BLENDER_BACKUP = re.compile(r"\.blend(?:\d+|@)$", re.IGNORECASE)
LFS_POINTER = b"version https://git-lfs.github.com/spec/v1"


def portable_path(relative, seen):
    """@brief Reject paths that would collide or fail to extract on supported hosts."""
    for component in relative.parts:
        if (component[-1] in " ." or any(char in component for char in '<>:"\\|?*')
                or any(ord(char) < 32 for char in component)
                or re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", component.split(".")[0], re.IGNORECASE)):
            raise ValueError(f"Nonportable archive path: {relative}")
    for path in (relative, *relative.parents):
        spelling = path.as_posix()
        existing = seen.setdefault(spelling.casefold(), spelling)
        if existing != spelling:
            raise ValueError(f"Case collision in archive: {existing} and {spelling}")


def build(commit, output):
    """@brief Write an archive from one source commit and publish it atomically."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent, prefix=".reom-release-") as staging:
        temporary = Path(staging) / output.name
        seen_paths = {}
        files = set()
        command = ["git", "archive", "--format=tar", commit, "--", str(SOURCE)]
        with subprocess.Popen(command, cwd=REPO, stdout=subprocess.PIPE) as git:
            with tarfile.open(fileobj=git.stdout, mode="r|") as tree:
                with zipfile.ZipFile(temporary, "w") as archive:
                    archive.comment = f"CharMorph-db commit {commit}".encode("ascii")
                    for entry in tree:
                        path = PurePosixPath(entry.name)
                        if entry.isdir():
                            continue
                        relative = path.relative_to(SOURCE)
                        if BLENDER_BACKUP.search(relative.name):
                            continue
                        if not entry.isreg():
                            raise ValueError(f"Expected a regular source file: {path}")
                        portable_path(relative, seen_paths)
                        with tree.extractfile(entry) as source:
                            prefix = source.read(len(LFS_POINTER))
                            if prefix == LFS_POINTER:
                                raise ValueError(f"Unresolved Git LFS pointer: {path}")
                            member = zipfile.ZipInfo(str(PurePosixPath("reom") / relative))
                            member.compress_type = zipfile.ZIP_DEFLATED
                            member.create_system = 3
                            member.external_attr = (stat.S_IFREG | 0o644) << 16
                            with archive.open(member, "w") as destination:
                                destination.write(prefix)
                                copyfileobj(source, destination)
                        files.add(relative.as_posix())
            if git.wait():
                raise RuntimeError("Git could not archive the requested Reom source")
        missing = REQUIRED_FILES - files
        if missing:
            raise ValueError(f"Missing required Reom files: {', '.join(sorted(missing))}")
        temporary.replace(output)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-r", "--ref", default="HEAD", help="source commit or tag (default: HEAD)")
    parser.add_argument("-o", "--output", type=Path, default=Path("dist/reom.zip"),
                        help="output ZIP path (default: dist/reom.zip)")
    options = parser.parse_args(argv)
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "--verify", "--end-of-options", f"{options.ref}^{{commit}}"],
            cwd=REPO, text=True,
        ).strip()
        build(commit, options.output)
    except (OSError, RuntimeError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        print(f"Reom package failed: {error}", file=sys.stderr)
        return 1
    print(f"{options.output} ({commit})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
