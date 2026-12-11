import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "reference" / "quantum_real_pack.npz"
VERIFY = ROOT / "scripts" / "verify_quantum_real_pack.py"


def _run_verify(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(VERIFY), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_verify_pack_script() -> None:
    r = _run_verify("--quiet")
    assert r.returncode == 0, r.stderr


def test_pack_schema_and_no_internal_refs() -> None:
    with np.load(PACK, allow_pickle=False) as z:
        assert "tribunal_quantum" in z.files
        meta = json.loads(str(z["meta_json"]))
        trib = z["tribunal_quantum"]
        assert trib.ndim == 2
        assert trib.shape[1] == len(meta["columns"]["tribunal_quantum"])
        assert meta["counts"]["tribunal_quantum"] == trib.shape[0]
        text = str(z["meta_json"])
        assert "/content/" not in text
        assert "tribunal_v4.db" not in text
        assert "ibm_quantum_runs.db" not in text


def test_verify_pack_rejects_internal_db_ref(tmp_path: Path) -> None:
    with np.load(PACK, allow_pickle=False) as z:
        arrays = {k: z[k] for k in z.files}
    meta = json.loads(str(arrays["meta_json"]))
    meta["provenance"] += " /content/tribunal_v4.db"
    arrays["meta_json"] = np.array(json.dumps(meta))
    bad = tmp_path / "bad.npz"
    np.savez_compressed(bad, **arrays)

    r = _run_verify("--npz", str(bad), "--quiet")
    assert r.returncode == 1
    assert "ERRO" in r.stderr