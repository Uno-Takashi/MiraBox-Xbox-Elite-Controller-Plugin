"""The read-only rule (constitution I): the code reaches the operating system only as contracts/controller.md says."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "elite_controller"
CONTRACT = (ROOT / "specs" / "001-controller-battery" / "contracts" / "controller.md").read_text(encoding="utf-8")
NATIVE = re.compile(r"\b(?:WinDLL|CDLL|OleDLL|PyDLL|windll|cdll|oledll|LoadLibrary\w*|find_library)\b")
PROCESS = re.compile(r"\b(?:subprocess|Popen|os\.system|os\.popen|os\.spawn\w*|os\.exec\w*)\b")


def files_with(pattern):
    return {p.relative_to(SRC).as_posix() for p in SRC.rglob("*.py") if pattern.search(p.read_text(encoding="utf-8"))}


def test_native_functions_are_the_contract_s():
    table = CONTRACT.split("## macOS")[0]
    allowed = set(re.findall(r"^\| `(CM_\w+)`", table, re.M))
    code = (SRC / "adapters" / "controllers" / "cfgmgr.py").read_text(encoding="utf-8")
    used = set(re.findall(r"\bCM_[A-Z][a-z]\w+", code))  # CM_GETIDLIST_... are flags, not functions
    assert allowed and used == allowed
    assert all(name.startswith(("CM_Get_", "CM_Locate_")) for name in allowed)


def test_only_one_module_loads_a_native_library():
    assert files_with(NATIVE) == {"adapters/controllers/cfgmgr.py"}
    code = (SRC / "adapters" / "controllers" / "cfgmgr.py").read_text(encoding="utf-8")
    assert NATIVE.findall(code) == ["WinDLL"] and 'WinDLL("cfgmgr32")' in code


def test_only_the_macos_reader_starts_a_process():
    assert files_with(PROCESS) == {"adapters/controllers/macos.py"}
    code = (SRC / "adapters" / "controllers" / "macos.py").read_text(encoding="utf-8")
    assert '("/usr/sbin/system_profiler", "SPBluetoothDataType", "-json")' in code
    assert "/usr/sbin/system_profiler SPBluetoothDataType -json" in CONTRACT


def test_property_keys_are_the_contract_s():
    code = (SRC / "adapters" / "controllers" / "windows.py").read_text(encoding="utf-8")
    used = {(g.upper(), int(n)) for g, n in re.findall(r'"([0-9A-F-]{36})", (\d+)', code)}
    listed = {(g, int(n)) for g, n in re.findall(r"^\| `\{([0-9A-F-]{36})\} (\d+)`", CONTRACT, re.M)}
    assert used == listed and len(used) == 3
