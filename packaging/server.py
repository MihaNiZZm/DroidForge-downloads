"""Portable launcher for the unmodified DroidForge desktop package."""
import ctypes
from importlib.metadata import version
import os
from pathlib import Path
import sys
from threading import Thread
import webbrowser

from droidforge.__main__ import main as cli
from droidforge.web import WebServer


def configure_host():
    if sys.platform == "win32":
        for stream in (sys.stdout, sys.stderr):
            stream.reconfigure(encoding="utf-8")

    # Keep host programs such as adb on their ordinary system library path.
    if getattr(sys, "frozen", False):
        if sys.platform == "win32":
            ctypes.windll.kernel32.SetDllDirectoryW(None)
        elif sys.platform.startswith("linux") and "LD_LIBRARY_PATH" in os.environ:
            original = os.environ.get("LD_LIBRARY_PATH_ORIG")
            if original is None:
                os.environ.pop("LD_LIBRARY_PATH", None)
            else:
                os.environ["LD_LIBRARY_PATH"] = original

    home = Path.home() / "DroidForge"
    adb = "adb.exe" if os.name == "nt" else "adb"
    for folder in (Path(sys.executable).resolve().parent, home):
        tools = folder / "platform-tools"
        if (tools / adb).is_file():
            os.environ["PATH"] = str(tools) + os.pathsep + os.environ.get("PATH", os.defpath)
            break
    return home


def main():
    home = configure_host()
    if sys.argv[1:] == ["--version"]:
        print(f"DroidForge {version('droidforge')}")
        return 0
    if len(sys.argv) > 1:
        return cli()
    with WebServer(home / "projects", 0) as server:
        url = server.origin + "/"
        print(f"Открой {url} в браузере. Для остановки нажми Ctrl+C.", flush=True)
        Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
