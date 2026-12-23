"""Exercise the unpacked executable without a connected Android device."""
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from threading import Event, Thread
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener


def smoke_monitor(local, url, session):
    with local.open(url + "monitor", timeout=15) as page:
        html = page.read().decode("utf-8")
        assert 'id="monitor-import"' in html
        token = re.search(r'name="token" value="([^"]+)"', html)[1]
    original = session.read_bytes()
    later = json.dumps(dict(json.loads(original), started_at_utc="2026-12-17T16:00:00Z")).encode("utf-8")
    boundary = b"droidforge-packaging-test"
    parts = [b'Content-Disposition: form-data; name="token"\r\n\r\n' + token.encode("ascii")]
    for data in (original, later, original):
        parts.append(b'Content-Disposition: form-data; name="file"; filename="night.json"\r\n'
                     b"Content-Type: application/json\r\n\r\n" + data)
    body = b"".join(b"--" + boundary + b"\r\n" + part + b"\r\n" for part in parts) + b"--" + boundary + b"--\r\n"
    upload = Request(url + "monitor/import", body, {"Origin": url.rstrip("/"),
                     "Content-Type": "multipart/form-data; boundary=" + boundary.decode("ascii")})
    with local.open(upload, timeout=15) as page:
        keys = sorted(re.findall(r'name="before" value="([^"]+)"', page.read().decode("utf-8")))
        assert len(keys) == 2, keys
    with local.open(url + "monitor/session?" + urlencode(dict(id=keys[0], timezone="UTC")), timeout=15) as page:
        assert "Температура батареи" in page.read().decode("utf-8")
    with local.open(url + "monitor/compare?" +
                    urlencode(dict(before=keys[0], after=keys[1], timezone="UTC")), timeout=15) as page:
        assert "Медианы по ночам" in page.read().decode("utf-8")
    return keys


def smoke_experiment(local, url, project, baseline):
    with local.open(url + "experiments?" + urlencode(dict(project=project)), timeout=15) as page:
        token = re.search(r'name="token" value="([^"]+)"', page.read().decode("utf-8"))[1]
    body = urlencode(dict(token=token, action="start", project=project, timeout="60",
                          animations="", before=baseline)).encode("ascii")
    request = Request(url + "experiment/action", body, {"Origin": url.rstrip("/")})
    with local.open(request, timeout=15) as page:
        html = page.read().decode("utf-8")
        assert "/experiment?project=" in page.geturl() and "замеров «До» 1" in html and "60 с" in html


def smoke_history(local, url, before, after):
    with local.open(url + "history?" + urlencode(dict(project=after)), timeout=15) as page:
        html = page.read().decode("utf-8")
        assert "Снимков в истории 2" in html and "TEST1" in html and "TEST2" in html
    with local.open(url + "history/compare?" + urlencode(dict(before=before, after=after)), timeout=15) as page:
        html = page.read().decode("utf-8")
        assert "Снимки до и после" in html and "USB-идентификатор совпал" in html
        assert "Android 16" in html and "Android 17" in html and "<td>600 с</td><td>60 с</td>" in html


def smoke(executable, version):
    env = dict(os.environ)
    env.pop("PYTHONIOENCODING", None)
    env.pop("PYTHONUTF8", None)
    output = subprocess.check_output([executable, "--version"], env=env, encoding="utf-8", timeout=30)
    assert output.strip() == f"DroidForge {version}", output
    with TemporaryDirectory(prefix="droidforge-проверка-") as tmp:
        root = Path(tmp)
        profile = root / "scan.json"
        scan = dict(source="usb", device="davinci", name="Mi 9T", sdk=36, build="TEST1",
                    rom="unknown", platform=dict(android_release="16"))
        profile.write_text(json.dumps(scan), encoding="utf-8")
        project = root / "project"
        subprocess.run([executable, "project", "init", project, "--hardware", profile],
                       env=env, check=True, timeout=30)
        config = root / "settings.yaml"
        config.write_text("schema_version: 1\ndevice: davinci\nbuild: TEST1\nsettings:\n"
                          "  screen_timeout_ms: 60000\n", encoding="utf-8")
        subprocess.run([executable, "project", "configure", project, config], env=env, check=True, timeout=30)
        status = subprocess.check_output([executable, "project", "status", project, "--format", "json"],
                                         env=env, encoding="utf-8", timeout=30)
        report = json.loads(status)
        assert report["before"]["device"] == "davinci" and report["settings_state"] == "configured", report
        catalog = json.loads(subprocess.check_output([executable, "catalog", "list", "davinci", "--format", "json"],
                                                     env=env, encoding="utf-8", timeout=30))
        assert catalog["total"] >= 600 and catalog["found"] == 3
        presets = json.loads(subprocess.check_output([executable, "apps", "list"],
                                                    env=env, encoding="utf-8", timeout=30))
        assert len(presets["presets"]) >= 6
        app_help = subprocess.check_output([executable, "apps", "--help"], env=env, encoding="utf-8", timeout=30)
        assert all(action in app_help for action in ("devices", "prepare", "apply", "rollback", "status"))
        happ = json.loads(subprocess.check_output([executable, "apps", "plan", "happ"],
                                                 env=env, encoding="utf-8", timeout=30))
        assert happ["definition"]["package"] == "su.happ.proxyutility"
        firmware_help = subprocess.check_output([executable, "firmware-builder", "--help"],
                                                env=env, encoding="utf-8", timeout=30)
        actions = re.search(r"\{([^{}]+)\}", firmware_help)
        required_actions = {"prepare", "patch-source", "preflight", "build", "check-target-files"}
        assert actions and required_actions <= set(actions[1].split(",")), firmware_help
        target_help = subprocess.check_output([executable, "firmware-builder", "check-target-files", "--help"],
                                               env=env, encoding="utf-8", timeout=30)
        assert "--archive" in target_help and "--build-number" in target_help, target_help
        reference = root / "firmware-reference.json"
        reference.write_text(subprocess.check_output([executable, "firmware-builder", "reference"],
                                                     env=env, encoding="utf-8", timeout=30), encoding="utf-8")
        legacy = json.loads(reference.read_text(encoding="utf-8"))
        assert legacy["schema_version"] == 1 and legacy["features"]["performance_profiles"] is False, legacy
        planned = json.loads(subprocess.check_output([executable, "firmware-builder", "plan", reference],
                                                     env=env, encoding="utf-8", timeout=30))
        assert planned["input_checks"]["status"] == "not_checked" and planned["execution_authorized"] is False
        latest_reference = root / "firmware-latest-reference.json"
        latest_reference.write_text(subprocess.check_output([executable, "firmware-builder", "reference", "--profile", "latest"],
                                                            env=env, encoding="utf-8", timeout=30), encoding="utf-8")
        latest = json.loads(latest_reference.read_text(encoding="utf-8"))
        assert latest["schema_version"] == 2, latest
        assert latest["features"]["performance_profiles"] is True and latest["features"]["usb_input_test"] is True, latest
        latest_plan = json.loads(subprocess.check_output([executable, "firmware-builder", "plan", latest_reference],
                                                         env=env, encoding="utf-8", timeout=30))
        assert latest_plan["input_checks"]["status"] == "not_checked" and latest_plan["execution_authorized"] is False

        output = root / "night.html"
        session = root / "night.json"
        sample = dict(interactive=False, external_power=False, discharging=True, battery_deci_c=250,
                      voltage_mv=4110, current_ua=-30200, thermal_status=0)
        session.write_text(json.dumps(dict(source="droidforge_monitor", schema_version=1, device="davinci",
                           sdk=36, started_at_utc="2026-12-16T16:00:00Z", state="finished",
                           summary=dict(duration_ms=3600000, interactive_ms=0, sleep_ms=3540000,
                                        peak_battery_c=25, discharged_mah=20, average_ma=20,
                                        unavailable_reason=None),
                           samples=[dict(sample, elapsed_ms=0, uptime_ms=0, charge_uah=3200000, level_percent=80),
                                    dict(sample, elapsed_ms=3600000, uptime_ms=60000, charge_uah=3180000,
                                         level_percent=79)])), encoding="utf-8")
        imported = subprocess.check_output(
            [executable, "monitor", "import", session, "--directory", root / "monitor", "--format", "json"],
            env=env, encoding="utf-8", timeout=30,
        )
        assert Path(json.loads(imported)["path"]).is_file(), imported
        subprocess.run([executable, "monitor", "analyze", session, "--html", output],
                       env=dict(env, PYTHONTZPATH=""), check=True, timeout=30)
        assert "Глубокий сон" in output.read_text(encoding="utf-8")

        workspace = root / "projects"
        before, after = "a" * 32, "b" * 32
        for key, snapshot, day, timeout in (
            (before, scan, 16, "600000"),
            (after, dict(scan, sdk=37, build="TEST2", platform=dict(android_release="17")), 17, "60000"),
        ):
            profile.write_text(json.dumps(snapshot), encoding="utf-8")
            web_project = workspace / key
            subprocess.run([executable, "project", "init", web_project, "--hardware", profile],
                           env=env, check=True, timeout=30)
            project_id = json.loads((web_project / "project.json").read_text(encoding="utf-8"))["id"]
            web = dict(project_id=project_id, usb_id="b" * 64, settings_user="0",
                       observed={"screen_off_timeout": timeout}, scanned_at=f"2026-12-{day}T16:00:00+00:00")
            (web_project / "web.json").write_text(json.dumps(web), encoding="utf-8")
        server = subprocess.Popen([executable, "web", "--workspace", root / "projects"],
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, encoding="utf-8")
        ready = Event()
        lines = []

        def read_output():
            for line in server.stdout:
                lines.append(line)
                if re.search(r"http://127\.0\.0\.1:[0-9]+/", line):
                    ready.set()

        reader = Thread(target=read_output, daemon=True)
        reader.start()
        try:
            assert ready.wait(30), "".join(lines)
            url = re.search(r"http://127\.0\.0\.1:[0-9]+/", "".join(lines))[0]
            local = build_opener(ProxyHandler({}))
            with local.open(url, timeout=15) as page:
                html = page.read().decode("utf-8")
                assert page.status == 200 and 'href="/connect">Подключить телефон</a>' in html
                assert 'href="/demo">Открыть демо</a>' in html
                assert 'href="/monitor#monitor-import">Импортировать ночной замер</a>' in html
                assert "Сохранённые сканы" in html
            with local.open(url + "connect", timeout=15) as page:
                html = page.read().decode("utf-8")
                assert page.status == 200 and "Включи USB-отладку" in html and "Подключи и разреши доступ" in html
                assert 'method="get" action="/connect"' in html and "Проверить подключение" in html
            with local.open(url + "demo?timeout=60&animations=", timeout=15) as page:
                html = page.read().decode("utf-8")
                assert page.status == 200 and "Демо-профиль" in html and "<td>600 с</td><td>60 с</td>" in html
            with local.open(url + "catalog?q=davinci", timeout=15) as page:
                html = page.read().decode("utf-8")
                assert page.status == 200 and "davinci_variant1" in html and "davinci_variant3" in html
            with local.open(url + "catalog?id=davinci_variant1", timeout=15) as page:
                html = page.read().decode("utf-8")
                assert page.status == 200 and "M1903F10G" in html and "Snapdragon 730" in html
            with local.open(url + "catalog?project=" + before, timeout=15) as page:
                html = page.read().decode("utf-8")
                assert page.status == 200 and "Сопоставление с каталогом" in html and "Mi 9T" in html
            nights = smoke_monitor(local, url, session)
            smoke_experiment(local, url, before, nights[0])
            smoke_history(local, url, before, after)
        finally:
            server.terminate()
            try:
                server.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
            reader.join(2)
    print(f"Verified DroidForge {version}: start screen, catalog, app presets, legacy and latest firmware plans, Monitor, experiments and history", flush=True)
