"""Build and smoke-test a native portable archive from the public release wheel."""
import argparse
from hashlib import sha256
from importlib.metadata import distribution
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

from smoke_server import smoke


VERSION = "1.7.0"
WHEEL = f"droidforge-{VERSION}-py3-none-any.whl"
WHEEL_SHA256 = "24e2e773d461a30df5d15fa1dbacc7d0116bdee826132ea0a5c57ebdd9a4805f"
WHEEL_URL = f"https://github.com/MihaNiZZm/DroidForge-downloads/releases/download/v{VERSION}/{WHEEL}"
HERE = Path(__file__).resolve().parent
TARGETS = {
    "windows-x64": ("Windows", "x86_64"),
    "linux-x64": ("Linux", "x86_64"),
    "macos-arm64": ("Darwin", "arm64"),
    "macos-x64": ("Darwin", "x86_64"),
}


def run(*arguments):
    subprocess.run(arguments, check=True)


def fetch(url, limit):
    with urlopen(url, timeout=30) as response:
        payload = response.read(limit + 1)
    if len(payload) > limit:
        raise ValueError(f"Oversized download from {url}")
    return payload


def add_notices(bundle):
    notices = bundle / "licenses"
    notices.mkdir()
    prefix = Path(sys.base_prefix)
    local = next((path for path in (prefix / "LICENSE.txt", prefix / "LICENSE") if path.is_file()), None)
    if local is not None:
        shutil.copyfile(local, notices / "Python.txt")
    else:
        python = platform.python_version()
        payload = fetch(f"https://raw.githubusercontent.com/python/cpython/v{python}/LICENSE", 150_000)
        if b"PYTHON SOFTWARE FOUNDATION LICENSE" not in payload:
            raise ValueError("Python license download is incomplete")
        (notices / "Python.txt").write_bytes(payload)
    for name in ("PyYAML", "tzdata"):
        package = distribution(name)
        licenses = [file for file in package.files or () if file.name.upper().startswith(("LICENSE", "COPYING"))]
        if not licenses:
            raise ValueError(f"No license was found for {name}")
        for index, file in enumerate(licenses, start=1):
            shutil.copyfile(file.locate(), notices / f"{name}-{index}.txt")


def build(target, output):
    machine = platform.machine().lower().replace("amd64", "x86_64").replace("aarch64", "arm64")
    if (platform.system(), machine) != TARGETS[target]:
        raise ValueError(f"{target} cannot be built on {platform.system()} {machine}")
    output.mkdir(parents=True, exist_ok=True)
    name = f"DroidForge-Server-{VERSION}-{target}"
    windows = target.startswith("windows")
    with TemporaryDirectory(prefix="droidforge-build-") as tmp:
        work = Path(tmp)
        wheel = work / WHEEL
        payload = fetch(WHEEL_URL, 1_000_000)
        if sha256(payload).hexdigest() != WHEEL_SHA256:
            raise ValueError("The published wheel differs from the verified release")
        wheel.write_bytes(payload)
        run(sys.executable, "-m", "pip", "install", "pyinstaller==6.22.3", "PyYAML==6.0.5",
            "tzdata==2026.6", str(wheel))
        run(sys.executable, "-m", "PyInstaller", "--onedir", "--noupx", "--name", "DroidForge",
            "--distpath", str(work / "dist"), "--workpath", str(work / "build"), "--specpath", str(work),
            "--collect-data", "droidforge", "--collect-data", "tzdata", "--copy-metadata", "droidforge",
            str(HERE / "server.py"))
        bundle = work / "dist" / "DroidForge"
        shutil.copyfile(HERE / "START.md", bundle / "START.md")
        add_notices(bundle)
        bundle = bundle.rename(work / name)

        archive = work / (name + (".zip" if windows else ".tar.gz"))
        extracted = work / "extracted"
        if windows:
            shutil.make_archive(str(archive.with_suffix("")), "zip", work, name)
            with ZipFile(archive) as reader:
                reader.extractall(extracted)
        else:
            with tarfile.open(archive, "w:gz") as writer:
                writer.add(bundle, arcname=name)
            with tarfile.open(archive, "r:gz") as reader:
                reader.extractall(extracted, filter="data")
        executable = extracted / name / ("DroidForge.exe" if windows else "DroidForge")
        smoke(executable, VERSION)
        dest = output / archive.name
        shutil.copyfile(archive, dest)
    print(f"Built {dest}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=TARGETS, required=True)
    parser.add_argument("--output", type=Path, default=Path("dist"))
    args = parser.parse_args()
    build(args.target, args.output.resolve())
