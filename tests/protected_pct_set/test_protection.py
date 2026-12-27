"""Run the role's command against a pct that enforces protection."""

import os
import subprocess
from pathlib import Path

import pytest
import yaml

ROLE = Path(__file__).resolve().parents[2] / "roles/protected_pct_set"
FAKE_PCT = """#!/bin/sh
echo "$*" >> "$LOG"
case "$1 $3" in
  "config "*) echo "protection: $(cat "$STATE")"; exit 0 ;;
  "set --protection") [ "$FAIL_STEP" = "$4" ] && exit 2; echo "$4" > "$STATE"; exit 0 ;;
esac
[ "$(cat "$STATE")" = 1 ] && exit 25
[ "$FAIL_STEP" = change ] && exit 3
exit 0
"""


@pytest.mark.parametrize(
    "protected, failure, result, final",
    [(1, "", 0, 1), (0, "", 0, 0), (1, "change", 3, 1), (1, "0", 1, 1), (1, "1", 1, 0)],
)
def test_protection(tmp_path, protected, failure, result, final):
    pct = tmp_path / "pct"
    pct.write_text(FAKE_PCT)
    pct.chmod(0o755)
    state, log = tmp_path / "state", tmp_path / "log"
    state.write_text(str(protected))
    script = yaml.safe_load((ROLE / "defaults/main.yml").read_text())["protected_pct_set_script"]
    process = subprocess.run(
        ["sh", "-c", script, "sh", "101", "--mp1", "store:120,mp=/models"],
        env=dict(os.environ, PATH=f"{tmp_path}:{os.environ['PATH']}", STATE=str(state), LOG=str(log), FAIL_STEP=failure),
        check=False,
    )
    assert process.returncode == result
    assert state.read_text().strip() == str(final)
    calls = ["config 101"]
    if protected:
        calls.append("set 101 --protection 0")
    if failure != "0":
        calls.append("set 101 --mp1 store:120,mp=/models")
        if protected:
            calls.append("set 101 --protection 1")
    assert log.read_text().splitlines() == calls
