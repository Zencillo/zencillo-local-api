import json
import subprocess
import sys
import time
from urllib.request import urlopen

import pytest

from app.core.machine_secret import save
@pytest.mark.skipif(sys.platform != "win32", reason="DPAPI Windows fixture")
def test_service_runner_http_start_and_restart(tmp_path):
    save(tmp_path / "jwt.dpapi", "fixture-token-signing-key-not-for-station")
    config = tmp_path / "AUTOMATIZACION.security_zen"
    port = 8765
    command = [sys.executable, "-m", "app.station_service", "--config", str(config)]
    check = subprocess.run([*command, "--check"], capture_output=True, timeout=10)
    assert check.returncode == 1
    assert b"Perfil SQL" in check.stderr
    for _ in range(2):
        with subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              creationflags=subprocess.CREATE_NO_WINDOW) as process:
            try:
                deadline = time.monotonic() + 12
                while process.poll() is None and time.monotonic() < deadline:
                    try:
                        with urlopen(f"http://127.0.0.1:{port}/healthz", timeout=1) as response:
                            assert json.load(response) == {"status": "ok"}
                        break
                    except OSError:
                        time.sleep(0.1)
                else:
                    pytest.fail("El ejecutor HTTP no inició.")
            finally:
                process.terminate()
                process.wait(timeout=5)
