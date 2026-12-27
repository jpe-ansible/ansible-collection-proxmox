"""Exercise the installed hook body with a loopback listener and closed ports."""

import shlex
import socket
import subprocess
from pathlib import Path

import jinja2
import yaml


def test_proxy_detection():
    tasks = yaml.safe_load((Path(__file__).resolve().parents[1] / "roles/pve_repositories/tasks/main.yml").read_text(encoding="utf-8"))
    hook = next(t["ansible.builtin.copy"]["content"] for t in tasks
                if t.get("ansible.builtin.copy", {}).get("dest") == "/usr/local/bin/apt-proxy-detect")
    engine = jinja2.Environment(undefined=jinja2.StrictUndefined)
    engine.filters["quote"] = shlex.quote
    template = engine.from_string(hook)

    def detect(urls, port=3142):
        script = template.render(pve_repositories_apt_proxies=urls, pve_repositories_apt_proxy_default_port=port)
        return subprocess.run(["bash"], input=script, text=True, check=True, capture_output=True, timeout=30).stdout.strip()

    base = "http://localhost"
    with socket.socket() as listener, socket.socket() as closed, socket.socket() as second:
        for sock in (listener, closed, second):
            sock.bind(("localhost", 0))
        listener.listen(8)
        live_port = listener.getsockname()[1]
        dead_port = closed.getsockname()[1]
        live = f"{base}:{live_port}"
        dead = f"{base}:{dead_port}"
        with socket.create_connection(("localhost", live_port), 2):
            pass
        with socket.socket() as probe:
            assert probe.connect_ex(("localhost", dead_port)) != 0
        assert detect([dead, live]) == live
        assert detect([live]) == live
        assert detect([dead, f"{base}:{second.getsockname()[1]}"]) == "DIRECT"
        assert detect([live, dead]) == live
        assert detect([base], live_port) == base
        assert detect([base], dead_port) == "DIRECT"
    assert detect([live]) == "DIRECT"
