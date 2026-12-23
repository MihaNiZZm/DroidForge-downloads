"""Build and smoke-test a native portable archive from the public release wheel."""
import argparse
from ast import literal_eval
from hashlib import sha256
from importlib.metadata import distribution
from pathlib import Path
import platform
import re
import shutil
import ssl
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

from smoke_server import smoke


VERSION = "1.15.0"
WHEEL = f"droidforge-{VERSION}-py3-none-any.whl"
WHEEL_SHA256 = "3a04a93d31d59403147485fe4fcc74c3615a0bf3a1b48e68525916d4bcfb7a09"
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


def copy_notice(notices, name, url):
    payload = fetch(url, 250_000)
    if not payload.strip():
        raise ValueError(f"No notice text for {name}")
    (notices / f"{name}.txt").write_bytes(payload)


def linux_notices(notices, inventory):
    apt = shutil.which("dpkg-query")
    pacman = shutil.which("pacman")
    if not apt and not pacman:
        raise ValueError("Use the Ubuntu release workflow to collect Linux library notices")
    packages = set()
    binaries, = literal_eval(inventory.read_text(encoding="utf-8"))
    for name, source, kind in binaries:
        if kind != "BINARY" or not name.startswith("lib") or name.startswith("libpython"):
            continue
        path = str(Path(source).resolve())
        if apt:
            paths = [source, path]
            if path.startswith("/usr/lib/"):
                paths.append(path.removeprefix("/usr"))
            for candidate in dict.fromkeys(paths):
                result = subprocess.run([apt, "-S", candidate], capture_output=True, text=True)
                if result.returncode == 0:
                    packages.add(result.stdout.splitlines()[0].split(": ", 1)[0].split(":", 1)[0])
                    break
            else:
                raise ValueError(f"Unknown distribution package for {source}")
        else:
            packages.add(subprocess.check_output([pacman, "-Qoq", "--", path], text=True).strip())
    for package in sorted(packages):
        if apt:
            notice = Path("/usr/share/doc") / package / "copyright"
            shutil.copyfile(notice, notices / f"{package}.txt")
            for name in set(re.findall(r"/usr/share/common-licenses/([A-Za-z0-9.+-]+)",
                                       notice.read_text(encoding="utf-8", errors="replace"))):
                common = Path("/usr/share/common-licenses") / name
                if common.is_file():
                    shutil.copyfile(common, notices / f"Debian-{name}.txt")
        else:
            shutil.copytree(Path("/usr/share/licenses") / package, notices / package)


def add_notices(bundle, inventory):
    from yaml._yaml import get_version_string

    notices = bundle / "licenses"
    notices.mkdir()
    prefix = Path(sys.base_prefix)
    cpython = f"https://raw.githubusercontent.com/python/cpython/v{platform.python_version()}"
    local = next((path for path in (prefix / "LICENSE.txt", prefix / "LICENSE") if path.is_file()), None)
    if local is not None:
        shutil.copyfile(local, notices / "Python.txt")
    else:
        copy_notice(notices, "Python", f"{cpython}/LICENSE")
    copy_notice(notices, "Python-components", f"{cpython}/Doc/license.rst")
    copy_notice(notices, "LibYAML", f"https://raw.githubusercontent.com/yaml/libyaml/{get_version_string()}/License")
    for name in ("PyInstaller", "pyinstaller-hooks-contrib", "PyYAML", "tzdata"):
        package = distribution(name)
        licenses = [file for file in package.files or () if file.name.upper().startswith(("LICENSE", "COPYING"))]
        if not licenses:
            raise ValueError(f"No license was found for {name}")
        for index, file in enumerate(licenses, start=1):
            shutil.copyfile(file.locate(), notices / f"{name}-{index}.txt")
    if sys.platform.startswith("linux"):
        linux_notices(notices, inventory)
    else:
        openssl = ".".join(map(str, ssl.OPENSSL_VERSION_INFO[:3]))
        copy_notice(notices, "OpenSSL", f"https://raw.githubusercontent.com/openssl/openssl/openssl-{openssl}/LICENSE.txt")
        if sys.platform == "win32":
            deps = "https://raw.githubusercontent.com/python/cpython-bin-deps"
            copy_notice(notices, "libffi", f"{deps}/libffi-3.4.4/LICENSE")
            copy_notice(notices, "Microsoft-CRT", f"{cpython}/PC/crtlicense.txt")
            source_deps = "https://raw.githubusercontent.com/python/cpython-source-deps"
            copy_notice(notices, "XZ", f"{source_deps}/xz-5.2.5/COPYING")
        else:
            copy_notice(notices, "XZ", "https://raw.githubusercontent.com/tukaani-project/xz/v5.2.3/COPYING")


def build(target, output):
    machine = platform.machine().lower().replace("amd64", "x86_64").replace("aarch64", "arm64")
    if (platform.system(), machine) != TARGETS[target]:
        raise ValueError(f"{target} cannot be built on {platform.system()} {machine}")
    if re.fullmatch(r"[0-9a-f]{64}", WHEEL_SHA256) is None:
        raise ValueError("Set the verified release wheel SHA-256 before building")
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
        add_notices(bundle, work / "build" / "DroidForge" / "COLLECT-00.toc")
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
