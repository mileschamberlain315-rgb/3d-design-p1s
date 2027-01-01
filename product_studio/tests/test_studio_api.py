"""
Wave 1 Ralph API & Sidecar Fuzz Critic Test Suite (`tests/test_studio_api.py`).

Tests all critical 3D Product Studio FastAPI sidecar endpoints end-to-end via
`fastapi.testclient.TestClient(app)`, records per-endpoint latency timings,
probes fuzz/edge cases, and cleanly restores the live SQLite DB, session state,
outputs, and uploads back to the seeded `'p1s-trex-walking-mech'` state on exit.
"""
from __future__ import annotations

import io
import json
import shutil
import sqlite3
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List

import pytest
import trimesh
from fastapi.testclient import TestClient

STUDIO_ROOT = Path(__file__).resolve().parent.parent
if str(STUDIO_ROOT) not in sys.path:
    sys.path.insert(0, str(STUDIO_ROOT))

from app.main import (  # noqa: E402
    OUTPUTS_DIR,
    STATE_FILE,
    UPLOADS_DIR,
    app,
)
from app.ring_db import DB_PATH, TABS_CACHE_DIR  # noqa: E402


TIMINGS: List[Dict[str, Any]] = []


def _timed(label: str, fn, *args, **kwargs):
    t0 = time.perf_counter()
    res = fn(*args, **kwargs)
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    TIMINGS.append({
        "label": label,
        "status_code": getattr(res, "status_code", None),
        "elapsed_ms": elapsed_ms,
    })
    return res


def _backup_sqlite(src: Path, dst: Path) -> None:
    src_conn = sqlite3.connect(str(src), timeout=30.0)
    dst_conn = sqlite3.connect(str(dst))
    try:
        src_conn.backup(dst_conn)
    finally:
        dst_conn.close()
        src_conn.close()


@pytest.fixture(scope="session")
def client():
    """
    Provide a FastAPI TestClient while snapshotting and restoring live studio files
    (SQLite DB via WAL-safe backup API, session_state.json, outputs, uploads) so
    the running uvicorn sidecar and live DB stay clean after testing.
    """
    with tempfile.TemporaryDirectory(prefix="studio_api_snap_") as tmpdir:
        snap = Path(tmpdir)
        db_snap = snap / "ring_studio.db"
        if DB_PATH.exists():
            _backup_sqlite(DB_PATH, db_snap)

        pre_uploads = {p.name for p in UPLOADS_DIR.iterdir()} if UPLOADS_DIR.exists() else set()
        pre_outputs = {p.name for p in OUTPUTS_DIR.iterdir()} if OUTPUTS_DIR.exists() else set()

        tracked_output_files = [
            "session_state.json",
            "foundry_spec_sheet.json",
            "foundry_spec_sheet.md",
            "antigravity_inbox.jsonl",
            "current_ring.stl",
            "current_ring.obj",
            "current_ring.3mf",
            "current_ring.stp",
            "current_ring.glb",
            "current_ring_wax_prescaled.stl",
        ]
        saved_files: Dict[str, Path] = {}
        for fname in tracked_output_files:
            fpath = OUTPUTS_DIR / fname
            if fpath.exists():
                dst = snap / fname
                shutil.copy2(fpath, dst)
                saved_files[fname] = dst

        tabs_snap = snap / "tabs"
        if TABS_CACHE_DIR.exists():
            shutil.copytree(TABS_CACHE_DIR, tabs_snap)

        test_client = TestClient(app, raise_server_exceptions=False)
        try:
            yield test_client
        finally:
            # 1. Explicitly select seeded T-Rex tab via API first
            try:
                test_client.post("/api/tabs/select", json={"tab_id": "p1s-trex-walking-mech"})
            except Exception:
                pass

            # 2. Clean up any newly created upload/output artifacts from tests
            #    (NEVER unlink SQLite WAL/SHM sidecar files while SQLite is in WAL mode!)
            if UPLOADS_DIR.exists():
                for p in UPLOADS_DIR.iterdir():
                    if p.name not in pre_uploads and p.is_file():
                        p.unlink(missing_ok=True)
            if OUTPUTS_DIR.exists():
                for p in OUTPUTS_DIR.iterdir():
                    if p.name.startswith("ring_studio.db"):
                        continue
                    if p.name not in pre_outputs and p.is_file():
                        p.unlink(missing_ok=True)

            # 3. Restore cached tab STLs
            if tabs_snap.exists():
                TABS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
                for p in tabs_snap.iterdir():
                    if p.is_file():
                        shutil.copy2(p, TABS_CACHE_DIR / p.name)

            # 4. Restore tracked output files atomically
            for fname, src in saved_files.items():
                target = OUTPUTS_DIR / fname
                tmp_target = target.with_suffix(target.suffix + ".restore_tmp")
                shutil.copy2(src, tmp_target)
                tmp_target.replace(target)

            # 5. Restore SQLite DB cleanly via WAL-safe sqlite3.backup()
            if db_snap.exists():
                _backup_sqlite(db_snap, DB_PATH)

            # Print timing telemetry summary for audit inspection
            print("\n=== STUDIO API LATENCY SUMMARY ===")
            for rec in TIMINGS:
                print(f"  {rec['label']:<55s} HTTP {rec['status_code']}  {rec['elapsed_ms']:8.1f} ms")

            # 6. Verify restored live state is clean and on p1s-trex-walking-mech
            verify = test_client.get("/api/state")
            if verify.status_code == 200:
                vdata = verify.json()
                assert vdata.get("active_tab_id") == "p1s-trex-walking-mech"
                assert vdata.get("parameters", {}).get("generator_mode") == "trex_walking_mech"


# ---------------------------------------------------------------------------
# 1. Index HTML & Static Shell
# ---------------------------------------------------------------------------
def test_01_get_index_html(client: TestClient):
    resp = _timed("GET /", client.get, "/")
    assert resp.status_code == 200
    body = resp.text
    assert "3D PRODUCT STUDIO" in body
    assert "product_studio_addon.js" in body


# ---------------------------------------------------------------------------
# 2. Initial State & Seeded P1S Products
# ---------------------------------------------------------------------------
def test_02_get_state_seeded_p1s_products(client: TestClient):
    resp = _timed("GET /api/state", client.get, "/api/state")
    assert resp.status_code == 200
    data = resp.json()

    folder_ids = {f["folder_id"] for f in data.get("ring_folders", [])}
    assert "p1s_products" in folder_ids

    p1s_tabs = [t for t in data.get("ring_tabs", []) if t.get("folder_id") == "p1s_products"]
    p1s_tab_ids = {t["tab_id"] for t in p1s_tabs}
    expected_p1s_tabs = {
        "p1s-trex-walking-mech",
        "p1s-utahraptor",
        "p1s-allosaurus",
        "p1s-trex-baby-hatchling",
        "p1s-trex-compact-m1",
        "p1s-trex-micro-m2",
        "p1s-trex-vara-tendon-apex",
        "p1s-trex-varb-intellisaurus-gimbal",
        "p1s-trex-varc-biomech-muscular",
        "p1s-baby-vara-cute-tendon",
        "p1s-baby-varb-intellisaurus-playful",
        "p1s-baby-varc-chubby-biomech",
        "p1s-utahraptor-vara-stalker-tendon",
        "p1s-utahraptor-varb-intellisaurus-sprint",
        "p1s-utahraptor-varc-sickle-biomech",
        "p1s-allosaurus-vara-jurassic-tendon",
        "p1s-allosaurus-varb-intellisaurus-hatchet",
        "p1s-allosaurus-varc-crested-biomech",
        "p1s-rc-engine-hoist",
        "p1s-dx8-stand",
        "p1s-techdeck-obstacles",
        "p1s-rc-crawler-garage",
    }
    assert len(p1s_tabs) == 22
    assert p1s_tab_ids == expected_p1s_tabs


# ---------------------------------------------------------------------------
# 3. Product Catalog
# ---------------------------------------------------------------------------
def test_03_get_product_catalog(client: TestClient):
    resp = _timed("GET /api/product_catalog", client.get, "/api/product_catalog")
    assert resp.status_code == 200
    data = resp.json()
    assert data.get("status") == "ok"

    expected_modes = {
        "trex_walking_mech",
        "utahraptor_v1_0",
        "allosaurus_v1_0",
        "trex_baby_hatchling",
        "trex_compact_m1",
        "trex_micro_m2",
        "trex_varA_tendon_apex",
        "trex_varB_intellisaurus_gimbal",
        "trex_varC_biomech_muscular",
        "baby_varA_cute_tendon",
        "baby_varB_intellisaurus_playful",
        "baby_varC_chubby_biomech",
        "utahraptor_varA_stalker_tendon",
        "utahraptor_varB_intellisaurus_sprint",
        "utahraptor_varC_sickle_biomech",
        "allosaurus_varA_jurassic_tendon",
        "allosaurus_varB_intellisaurus_hatchet",
        "allosaurus_varC_crested_biomech",
        "rc_engine_hoist",
        "dx8_stand",
        "techdeck_obstacles",
        "rc_crawler_garage",
        "custom_stl_studio",
    }
    assert set(data.get("product_modes", [])) == expected_modes

    filaments = data.get("filaments", {})
    for key in ("pla", "pla_white", "petg", "abs", "asa", "tpu"):
        assert key in filaments
        spec = filaments[key]
        assert spec["density_g_cm3"] > 0
        assert spec["nozzle_c"] > 150
        assert spec["bed_c"] > 0
        assert "cost_per_kg_usd" in spec


# ---------------------------------------------------------------------------
# 4. Tab Switching across all 5 P1S Products + Sandworm Master + Restore
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "tab_id,expect_product",
    [
        ("p1s-utahraptor", True),
        ("p1s-allosaurus", True),
        ("p1s-trex-baby-hatchling", True),
        ("p1s-trex-compact-m1", True),
        ("p1s-trex-micro-m2", True),
        ("p1s-rc-engine-hoist", True),
        ("p1s-dx8-stand", True),
        ("p1s-techdeck-obstacles", True),
        ("p1s-rc-crawler-garage", True),
        ("sandworm-master", False),
        ("p1s-trex-walking-mech", True),
    ],
)
def test_04_tabs_select_sequence(client: TestClient, tab_id: str, expect_product: bool):
    resp = _timed(f"POST /api/tabs/select ({tab_id})", client.post, "/api/tabs/select", json={"tab_id": tab_id})
    assert resp.status_code == 200, f"Unexpected status for {tab_id}: {resp.text}"
    data = resp.json()
    assert data["active_tab_id"] == tab_id
    build = data["build"]
    assert build["mesh_stats"]["is_watertight"] is True, f"{tab_id} mesh is NOT watertight!"

    if expect_product:
        assert build.get("is_product_mode") is True
        assert isinstance(build.get("physics"), dict) and build["physics"].get("mass")
        assert isinstance(build.get("dfm"), dict) and build["dfm"].get("checks")
    else:
        assert build.get("is_product_mode") is False


# ---------------------------------------------------------------------------
# 5. Parametric Generation & Physics Mass Delta
# ---------------------------------------------------------------------------
def test_05_generate_product_param_changes(client: TestClient):
    # Ensure baseline on T-Rex Walking Mech
    st_before = client.get("/api/state").json()
    assert st_before["active_tab_id"] == "p1s-trex-walking-mech"
    hist_len_before = len(st_before["ring_history"]["entries"])
    mass_before = st_before["last_build"]["physics"]["mass"]["printed_g"]

    resp = _timed(
        "POST /api/generate (jaw=36, petg, infill=20)",
        client.post,
        "/api/generate",
        json={
            "parameters": {
                "jaw_open_deg": 36.0,
                "filament_type": "petg",
                "infill_pct": 20.0,
            },
            "reason": "Test PETG + 20% infill + 36 deg jaw",
        },
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["parameters"]["jaw_open_deg"] == pytest.approx(36.0)
    assert data["parameters"]["filament_type"] == "petg"
    assert data["parameters"]["infill_pct"] == pytest.approx(20.0)

    hist_entries = data["ring_history"]["entries"]
    assert len(hist_entries) == hist_len_before + 1
    assert data["ring_history"]["cursor"] == len(hist_entries) - 1

    mass_after = data["build"]["physics"]["mass"]["printed_g"]
    assert mass_after > mass_before, f"Expected PETG+20% mass ({mass_after}g) > PLA+15% ({mass_before}g)"
    assert data["build"]["mesh_stats"]["is_watertight"] is True


# ---------------------------------------------------------------------------
# 6. Natural-Language Chat Product Edits
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "message,expected_key,expected_val",
    [
        ("open jaw 35 deg", "jaw_open_deg", 35.0),
        ("switch to pla white", "filament_type", "pla_white"),
        ("25% infill", "infill_pct", 25.0),
    ],
)
def test_06_chat_natural_language_product_edits(
    client: TestClient, message: str, expected_key: str, expected_val: Any
):
    resp = _timed(f"POST /api/chat ({message})", client.post, "/api/chat", json={"message": message})
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert len(data.get("changes", [])) >= 1, f"Empty changes for chat '{message}'"
    actual = data["parameters"][expected_key]
    if isinstance(expected_val, float):
        assert actual == pytest.approx(expected_val)
    else:
        assert actual == expected_val
    assert data["build"]["mesh_stats"]["is_watertight"] is True


# ---------------------------------------------------------------------------
# 7. History Workflow: Checkpoint, Undo, Redo, Reset
# ---------------------------------------------------------------------------
def test_07a_history_canonical_routes_integrity(client: TestClient):
    """
    Test the actual canonical history endpoints (`/api/checkpoint`, `/api/undo`,
    `/api/redo`, `/api/reset_checkpoint`) verifying state & cursor integrity.
    """
    # Step A: Save a named checkpoint at current state (jaw=35, pla_white, infill=25)
    r_ckpt = _timed(
        "POST /api/checkpoint",
        client.post,
        "/api/checkpoint",
        json={"checkpoint_name": "Wave1 Test Ckpt"},
    )
    assert r_ckpt.status_code == 200, r_ckpt.text
    ckpt_data = r_ckpt.json()
    ckpt_cursor = ckpt_data["ring_history"]["cursor"]
    ckpt_jaw = ckpt_data["parameters"]["jaw_open_deg"]
    assert ckpt_data["checkpoint"]["checkpoint_name"] == "Wave1 Test Ckpt"
    assert ckpt_data["checkpoint"]["is_checkpoint"] is True

    # Step B: Make a parameter change after checkpoint (jaw_open_deg=12)
    r_edit = _timed(
        "POST /api/generate (post-ckpt jaw=12)",
        client.post,
        "/api/generate",
        json={"parameters": {"jaw_open_deg": 12.0}},
    )
    assert r_edit.status_code == 200
    edit_cursor = r_edit.json()["ring_history"]["cursor"]
    assert edit_cursor == ckpt_cursor + 1
    assert r_edit.json()["parameters"]["jaw_open_deg"] == pytest.approx(12.0)

    # Step C: Undo -> cursor decrements back to checkpoint, jaw reverts
    r_undo = _timed("POST /api/undo", client.post, "/api/undo")
    assert r_undo.status_code == 200, r_undo.text
    undo_data = r_undo.json()
    assert undo_data["ring_history"]["cursor"] == ckpt_cursor
    assert undo_data["parameters"]["jaw_open_deg"] == pytest.approx(ckpt_jaw)

    # Step D: Redo -> cursor increments back to post-ckpt edit, jaw=12
    r_redo = _timed("POST /api/redo", client.post, "/api/redo")
    assert r_redo.status_code == 200, r_redo.text
    redo_data = r_redo.json()
    assert redo_data["ring_history"]["cursor"] == edit_cursor
    assert redo_data["parameters"]["jaw_open_deg"] == pytest.approx(12.0)

    # Step E: Reset to checkpoint -> restores checkpoint params and appends reset step
    r_reset = _timed("POST /api/reset_checkpoint", client.post, "/api/reset_checkpoint")
    assert r_reset.status_code == 200, r_reset.text
    reset_data = r_reset.json()
    assert reset_data["restored_checkpoint"] == "Wave1 Test Ckpt"
    assert reset_data["parameters"]["jaw_open_deg"] == pytest.approx(ckpt_jaw)
    assert reset_data["ring_history"]["cursor"] == len(reset_data["ring_history"]["entries"]) - 1


def test_07b_history_prefixed_routes_audit(client: TestClient):
    """
    Audit check: verify whether `/api/history/{checkpoint,undo,redo,reset}` routes exist.
    Documented as a Wave 2 API-surface finding if missing (currently canonical routes
    live at `/api/checkpoint`, `/api/undo`, `/api/redo`, `/api/reset_checkpoint`).
    """
    statuses = {}
    for path in (
        "/api/history/checkpoint",
        "/api/history/undo",
        "/api/history/redo",
        "/api/history/reset",
    ):
        r = _timed(f"POST {path}", client.post, path, json={})
        statuses[path] = r.status_code
    assert all(code == 404 for code in statuses.values()), f"Unexpected status map: {statuses}"


# ---------------------------------------------------------------------------
# 8. Upload Mesh (Valid Binary STL + Bogus .txt + Empty .stl + Corrupt .stl)
# ---------------------------------------------------------------------------
def test_08a_upload_mesh_valid_stl_and_bogus_txt(client: TestClient):
    # Create valid watertight binary STL in-memory via trimesh
    box = trimesh.creation.box(extents=[40.0, 30.0, 20.0])
    stl_bytes = box.export(file_type="stl")
    assert isinstance(stl_bytes, (bytes, bytearray)) and len(stl_bytes) > 84

    r_ok = _timed(
        "POST /api/upload_mesh (valid binary STL)",
        client.post,
        "/api/upload_mesh",
        files={"file": ("wave1_test_box.stl", io.BytesIO(stl_bytes), "application/octet-stream")},
        data={"filament_type": "pla", "walls_count": "3", "infill_pct": "15"},
    )
    assert r_ok.status_code == 200, r_ok.text
    data = r_ok.json()
    assert data["status"] == "ok"
    assert data["parameters"]["generator_mode"] == "custom_stl_studio"
    assert data["build"]["mesh_stats"]["is_watertight"] is True
    assert isinstance(data["build"].get("physics"), dict) and data["build"]["physics"]["mass"]["printed_g"] > 0
    assert isinstance(data["build"].get("dfm"), dict) and len(data["build"]["dfm"]["checks"]) >= 1

    # Bogus .txt file -> HTTP 400
    r_bad_ext = _timed(
        "POST /api/upload_mesh (bogus .txt)",
        client.post,
        "/api/upload_mesh",
        files={"file": ("bogus_notes.txt", io.BytesIO(b"hello world"), "text/plain")},
    )
    assert r_bad_ext.status_code == 400

    # Empty .stl file -> HTTP 400
    r_empty = _timed(
        "POST /api/upload_mesh (empty .stl)",
        client.post,
        "/api/upload_mesh",
        files={"file": ("empty.stl", io.BytesIO(b""), "application/octet-stream")},
    )
    assert r_empty.status_code == 400


def test_08b_fuzz_upload_mesh_clobbers_active_seeded_tab(client: TestClient):
    """
    BUG PROBE (Wave 2): Uploading a custom STL while `p1s-trex-walking-mech` is active
    calls `save_session_state(state)` -> `save_tab_build_and_history(active_tab_id, ...)`,
    which overwrites the seeded `p1s-trex-walking-mech` SQLite row with `custom_stl_studio`!
    """
    st = client.get("/api/state").json()
    trex_tab = next(t for t in st["ring_tabs"] if t["tab_id"] == "p1s-trex-walking-mech")
    # This assertion intentionally fails if the bug exists — documenting the real DB clobber bug!
    assert trex_tab.get("generator_mode") == "trex_walking_mech", (
        f"BUG CONFIRMED: POST /api/upload_mesh clobbered seeded tab 'p1s-trex-walking-mech' "
        f"in SQLite! generator_mode became {trex_tab.get('generator_mode')!r}"
    )


def test_08c_fuzz_upload_mesh_corrupt_stl(client: TestClient):
    """
    BUG PROBE (Wave 2): Uploading garbage bytes with a `.stl` extension should return
    HTTP 400/422, not an unhandled HTTP 500 crash.
    """
    r_corrupt = _timed(
        "POST /api/upload_mesh (corrupt .stl)",
        client.post,
        "/api/upload_mesh",
        files={"file": ("corrupt_garbage.stl", io.BytesIO(b"NOT_A_VALID_STL_HEADER_XYZ"), "application/octet-stream")},
    )
    assert r_corrupt.status_code in (400, 422), (
        f"BUG CONFIRMED: corrupt .stl returned HTTP {r_corrupt.status_code} instead of 400/422"
    )


# ---------------------------------------------------------------------------
# 9. Physics Bipedal Gait Sweep
# ---------------------------------------------------------------------------
def test_09_physics_sweep_6_steps(client: TestClient):
    resp = _timed(
        "POST /api/physics_sweep (steps=6)",
        client.post,
        "/api/physics_sweep",
        json={"steps": 6},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "ok"
    assert data["steps"] == 6
    assert len(data["phases"]) == 6
    assert "min_margin_mm" in data
    assert "max_margin_mm" in data
    assert "mean_margin_mm" in data
    assert data["min_margin_mm"] <= data["mean_margin_mm"] <= data["max_margin_mm"]
    assert data["stable_count"] + data["unstable_count"] == 6


def test_09b_physics_sweep_clamped_bounds(client: TestClient):
    resp = _timed(
        "POST /api/physics_sweep (steps=1 -> clamp 4)",
        client.post,
        "/api/physics_sweep",
        json={"steps": 1},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["steps"] == 4
    assert len(data["phases"]) == 4


# ---------------------------------------------------------------------------
# 10. Edge Cases & Fuzzing (Invalid Tab, Extreme Sliders, Bad Types, Chat Fuzz)
# ---------------------------------------------------------------------------
def test_10a_invalid_tab_returns_404(client: TestClient):
    resp = _timed(
        "POST /api/tabs/select (invalid tab)",
        client.post,
        "/api/tabs/select",
        json={"tab_id": "nonexistent-tab-id-999"},
    )
    assert resp.status_code == 404


def test_10b_extreme_out_of_range_sliders_clamped(client: TestClient):
    # First force generator_mode back to trex_walking_mech (in case upload_mesh clobbered it)
    resp = _timed(
        "POST /api/generate (extreme sliders)",
        client.post,
        "/api/generate",
        json={
            "parameters": {
                "generator_mode": "trex_walking_mech",
                "product_plate": "assembled",
                "product_scale": 99.0,
                "scale": 99.0,
                "infill_pct": -50.0,
                "infill": -50.0,
                "walls_count": 999,
                "jaw_open_deg": 999.0,
                "skull_width_ratio": -5.0,
                "rib_count": 0,
                "tail_segments": 500,
                "leg_scale": 50.0,
                "foot_width_scale": -2.0,
                "neck_pitch_deg": 180.0,
                "neck_yaw_deg": -180.0,
            }
        },
    )
    assert resp.status_code == 200, f"Extreme sliders caused HTTP {resp.status_code}: {resp.text}"
    p = resp.json()["parameters"]
    assert 0.5 <= p["product_scale"] <= 2.0
    assert 0.0 <= p["infill_pct"] <= 100.0
    assert 2 <= p["walls_count"] <= 8
    assert 0.0 <= p["jaw_open_deg"] <= 42.0
    assert 0.56 <= p["skull_width_ratio"] <= 0.70
    assert 6 <= p["rib_count"] <= 12
    assert 6 <= p["tail_segments"] <= 12
    assert 0.85 <= p["leg_scale"] <= 1.20
    assert 0.85 <= p["foot_width_scale"] <= 1.25
    assert -22.0 <= p["neck_pitch_deg"] <= 20.0
    assert -35.0 <= p["neck_yaw_deg"] <= 35.0


def test_10c_fuzz_generate_non_numeric_slider_type(client: TestClient):
    """
    BUG PROBE (Wave 2): Passing a non-numeric string for a numeric parameter
    like `infill_pct='abc'` should return HTTP 400/422, not HTTP 500.
    """
    resp = _timed(
        "POST /api/generate (infill_pct='abc')",
        client.post,
        "/api/generate",
        json={"parameters": {"generator_mode": "trex_walking_mech", "infill_pct": "abc"}},
    )
    assert resp.status_code in (200, 400, 422), (
        f"BUG CONFIRMED: non-numeric infill_pct='abc' crashed with HTTP {resp.status_code}"
    )


def test_10d_fuzz_chat_substring_filament_collision(client: TestClient):
    """
    BUG PROBE (Wave 2): Unanchored substring matching (`'abs' in msg_lower`, `'pla' in msg_lower`)
    in `chat_engine.py` causes ordinary English words like 'display' or 'absolutely' to
    unintentionally switch the active filament type!
    """
    # Set filament to petg first
    client.post(
        "/api/generate",
        json={"parameters": {"generator_mode": "trex_walking_mech", "filament_type": "petg"}},
    )
    resp = _timed(
        "POST /api/chat (substring collision probe)",
        client.post,
        "/api/chat",
        json={"message": "open jaw 28 deg for display"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["parameters"]["filament_type"] == "petg", (
        f"BUG CONFIRMED: word 'display' (contains 'pla') accidentally switched filament "
        f"from 'petg' to {data['parameters']['filament_type']!r}! Changes: {data['changes']}"
    )


def test_10e_fuzz_chat_infill_word_order(client: TestClient):
    """
    UX/NLP PROBE (Wave 2): Natural phrasing 'set infill to 30%' (infill before number)
    vs '30% infill' (number before infill).
    """
    resp = _timed(
        "POST /api/chat ('set infill to 30%')",
        client.post,
        "/api/chat",
        json={"message": "set infill to 30%"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["parameters"]["infill_pct"] == pytest.approx(30.0), (
        f"UX GAP CONFIRMED: 'set infill to 30%' did not update infill_pct "
        f"(stayed {data['parameters']['infill_pct']}). Changes: {data['changes']}"
    )


# ---------------------------------------------------------------------------
# 11. T-Rex v15.1 / v15.0 / v14.1 / v14.0 / v13.1 / v13.0 / v12.1 / v12.0 / v11.1 / v11.0 / v10.1 / v10.0 / v9.2 / v9.1 / v9.0 / v8.3 24-Slot Dual-Gait (Walk + Run) Pose STL Regression
# ---------------------------------------------------------------------------
def test_trex_pose_stl_24_slot_v8_3(client: TestClient):
    """
    Verify GET /api/trex_pose_stl?phase=0.125&scale=1.0&mode=walk AND mode=run
    both return 200 OK with valid non-empty binary STLs (len > 84), and that
    app/main.py prefers `build_trex_v15_1_assembled_at_phase` (falling back to
    v15.0/v14.1/v14.0/v13.1/v13.0/v12.1/v12.0/v11.1/v11.0/v10.1/v10.0/v9.2/v9.1/v9.0/v8.3/v8.2) with 24 pose slots and cache >= 72.
    """
    import inspect
    from app import main as app_main

    assert app_main._TREX_POSE_SLOTS == 36
    assert app_main._TREX_POSE_CACHE_MAX >= 144
    src = inspect.getsource(app_main.get_trex_pose_stl)
    idx_v182 = src.find("build_trex_v18_2_assembled_at_phase")
    idx_v181 = src.find("build_trex_v18_1_assembled_at_phase")
    idx_v170 = src.find("build_trex_v17_0_assembled_at_phase")
    idx_v161 = src.find("build_trex_v16_1_assembled_at_phase")
    idx_v160 = src.find("build_trex_v16_0_assembled_at_phase")
    idx_v152 = src.find("build_trex_v15_2_assembled_at_phase")
    idx_v151 = src.find("build_trex_v15_1_assembled_at_phase")
    idx_v150 = src.find("build_trex_v15_0_assembled_at_phase")
    idx_v141 = src.find("build_trex_v14_1_assembled_at_phase")
    idx_v140 = src.find("build_trex_v14_0_assembled_at_phase")
    idx_v131 = src.find("build_trex_v13_1_assembled_at_phase")
    idx_v130 = src.find("build_trex_v13_0_assembled_at_phase")
    idx_v121 = src.find("build_trex_v12_1_assembled_at_phase")
    idx_v120 = src.find("build_trex_v12_0_assembled_at_phase")
    idx_v111 = src.find("build_trex_v11_1_assembled_at_phase")
    idx_v110 = src.find("build_trex_v11_0_assembled_at_phase")
    idx_v101 = src.find("build_trex_v10_1_assembled_at_phase")
    idx_v100 = src.find("build_trex_v10_0_assembled_at_phase")
    idx_v92 = src.find("build_trex_v9_2_assembled_at_phase")
    idx_v91 = src.find("build_trex_v9_1_assembled_at_phase")
    idx_v90 = src.find("build_trex_v9_0_assembled_at_phase")
    idx_v83 = src.find("build_trex_v8_3_assembled_at_phase")
    idx_v82 = src.find("build_trex_v8_2_assembled_at_phase")
    assert idx_v182 != -1, "get_trex_pose_stl must reference v18.2 pose builder"
    assert idx_v181 != -1, "get_trex_pose_stl must reference v18.1 pose builder"
    assert idx_v170 != -1, "get_trex_pose_stl must reference v17.0 pose builder"
    assert idx_v161 != -1, "get_trex_pose_stl must reference v16.1 pose builder"
    assert idx_v160 != -1, "get_trex_pose_stl must reference v16.0 pose builder"
    assert idx_v152 != -1, "get_trex_pose_stl must reference v15.2 pose builder"
    assert idx_v151 != -1, "get_trex_pose_stl must reference v15.1 pose builder"
    assert idx_v182 < idx_v181, "get_trex_pose_stl must prefer v18.2 over v18.1"
    assert idx_v181 < idx_v170, "get_trex_pose_stl must prefer v18.1 over v17.0"
    assert idx_v170 < idx_v161, "get_trex_pose_stl must prefer v17.0 over v16.1"
    assert idx_v161 < idx_v160, "get_trex_pose_stl must prefer v16.1 over v16.0"
    assert idx_v160 < idx_v152, "get_trex_pose_stl must prefer v16.0 over v15.2"
    assert idx_v152 < idx_v151, "get_trex_pose_stl must prefer v15.2 over v15.1"
    if idx_v151 != -1 and idx_v150 != -1:
        assert idx_v151 < idx_v150, "get_trex_pose_stl must prefer v15.1 over v15.0"
    assert idx_v150 != -1, "get_trex_pose_stl must reference v15.0 pose builder"
    if idx_v150 != -1 and idx_v141 != -1:
        assert idx_v150 < idx_v141, "get_trex_pose_stl must prefer v15.0 over v14.1"
    assert idx_v141 != -1, "get_trex_pose_stl must reference v14.1 pose builder"
    if idx_v141 != -1 and idx_v140 != -1:
        assert idx_v141 < idx_v140, "get_trex_pose_stl must prefer v14.1 over v14.0"
    if idx_v140 != -1 and idx_v131 != -1:
        assert idx_v140 < idx_v131, "get_trex_pose_stl must prefer v14.0 over v13.1"
    assert idx_v131 != -1, "get_trex_pose_stl must reference v13.1 pose builder"
    if idx_v131 != -1 and idx_v130 != -1:
        assert idx_v131 < idx_v130, "get_trex_pose_stl must prefer v13.1 over v13.0"
    if idx_v130 != -1 and idx_v121 != -1:
        assert idx_v130 < idx_v121, "get_trex_pose_stl must prefer v13.0 over v12.1"
    assert idx_v121 != -1, "get_trex_pose_stl must reference v12.1 pose builder"
    if idx_v121 != -1 and idx_v120 != -1:
        assert idx_v121 < idx_v120, "get_trex_pose_stl must prefer v12.1 over v12.0"
    if idx_v120 != -1 and idx_v111 != -1:
        assert idx_v120 < idx_v111, "get_trex_pose_stl must prefer v12.0 over v11.1"
    if idx_v111 != -1 and idx_v110 != -1:
        assert idx_v111 < idx_v110, "get_trex_pose_stl must prefer v11.1 over v11.0"
    if idx_v110 != -1 and idx_v101 != -1:
        assert idx_v110 < idx_v101, "get_trex_pose_stl must prefer v11.0 over v10.1"
    if idx_v101 != -1 and idx_v100 != -1:
        assert idx_v101 < idx_v100, "get_trex_pose_stl must prefer v10.1 over v10.0"
    if idx_v100 != -1 and idx_v92 != -1:
        assert idx_v100 < idx_v92, "get_trex_pose_stl must prefer v10.0 over v9.2"
    if idx_v92 != -1 and idx_v91 != -1:
        assert idx_v92 < idx_v91, "get_trex_pose_stl must prefer v9.2 over v9.1"
    if idx_v91 != -1 and idx_v90 != -1:
        assert idx_v91 < idx_v90, "get_trex_pose_stl must prefer v9.1 over v9.0"
    if idx_v90 != -1 and idx_v83 != -1:
        assert idx_v90 < idx_v83, "get_trex_pose_stl must prefer v9.0 over v8.3"
    if idx_v83 != -1 and idx_v82 != -1:
        assert idx_v83 < idx_v82, "get_trex_pose_stl must prefer v8.3 over v8.2"

    for edition in ("v18.2", "v18.1", "v17.0", "utahraptor", "allosaurus", "baby_hatchling", "compact_m1", "micro_m2"):
        for gait_mode in ("walk", "run"):
            url = f"/api/trex_pose_stl?phase=0.125&scale=1.0&mode={gait_mode}&edition={edition}"
            resp = _timed(f"GET {url}", client.get, url)
            assert resp.status_code == 200, f"edition={edition} mode={gait_mode}: {resp.text}"
            assert len(resp.content) > 84, f"edition={edition} mode={gait_mode}: expected binary STL (>84 bytes), got {len(resp.content)}"
            t_hdr = resp.headers.get("X-Trex-Pose-Telemetry")
            assert t_hdr, f"edition={edition} mode={gait_mode}: missing X-Trex-Pose-Telemetry header"
            telem = json.loads(t_hdr)
            for k in ("l_hip_deg", "r_hip_deg", "neck_yaw_deg", "neck_pitch_deg", "jaw_deg", "tail_yaw_deg", "body_heave_mm", "body_pitch_deg", "body_roll_deg"):
                assert k in telem, f"edition={edition} mode={gait_mode}: missing telemetry key {k!r}"
            assert abs(float(telem["l_hip_deg"])) > 0.1, f"edition={edition} mode={gait_mode}: expected non-zero l_hip_deg, got {telem['l_hip_deg']}"
            assert abs(float(telem["r_hip_deg"])) > 0.1, f"edition={edition} mode={gait_mode}: expected non-zero r_hip_deg, got {telem['r_hip_deg']}"
            assert abs(float(telem["neck_yaw_deg"])) > 0.1, f"edition={edition} mode={gait_mode}: expected non-zero fluid neck_yaw_deg, got {telem['neck_yaw_deg']}"
            assert abs(float(telem["tail_yaw_deg"])) > 0.1, f"edition={edition} mode={gait_mode}: expected non-zero fluid tail_yaw_deg, got {telem['tail_yaw_deg']}"
            if edition in ("v18.2", "v18.1", "v17.0"):
                assert telem.get("neck_style") == "clean_internal_spine"
            mesh = trimesh.load(io.BytesIO(resp.content), file_type="stl")
            assert len(mesh.faces) > 0, f"edition={edition} mode={gait_mode}: loaded STL has 0 faces"


def test_trex_walk_telemetry_endpoint(client: TestClient):
    """
    Verify GET /api/trex_walk_telemetry returns 36 exact CAD telemetry frames
    with fluid non-zero neck_yaw_deg, tail_yaw_deg, l_hip_deg, r_hip_deg across editions.
    """
    for edition in ("v18.2", "utahraptor", "allosaurus", "baby_hatchling", "compact_m1", "micro_m2"):
        url = f"/api/trex_walk_telemetry?mode=walk&edition={edition}&frames=36"
        resp = _timed(f"GET {url}", client.get, url)
        assert resp.status_code == 200, f"{url}: {resp.text}"
        data = resp.json()
        assert data["edition"] == edition
        assert data["mode"] == "walk"
        frames = data["frames"]
        assert len(frames) == 36
        assert max(abs(float(f["l_hip_deg"])) for f in frames) > 10.0
        assert max(abs(float(f["r_hip_deg"])) for f in frames) > 10.0
        assert max(abs(float(f["neck_yaw_deg"])) for f in frames) > 5.0
        assert max(abs(float(f["tail_yaw_deg"])) for f in frames) > 5.0
        if edition == "v18.2":
            assert frames[0].get("neck_style") == "clean_internal_spine"


def test_trex_servo_test_stl_endpoint(client: TestClient):
    """
    Verify GET /api/trex_servo_test_stl across v18.2, utahraptor, allosaurus, baby_hatchling, compact_m1, and micro_m2
    returns HTTP 200 with valid non-empty binary STLs, X-Trex-Pose-Telemetry header, and caches identical 1-deg rounded poses.
    """
    url = "/api/trex_servo_test_stl?edition=v18.2&neck_pitch=12&neck_yaw=18&jaw=30"
    resp = _timed(f"GET {url}", client.get, url)
    assert resp.status_code == 200, resp.text
    assert len(resp.content) > 84, f"Expected binary STL (>84 bytes), got {len(resp.content)}"
    t_hdr = resp.headers.get("X-Trex-Pose-Telemetry")
    assert t_hdr, "Expected X-Trex-Pose-Telemetry header on /api/trex_servo_test_stl"
    telem = json.loads(t_hdr)
    assert telem.get("neck_yaw_deg") == pytest.approx(18.0, abs=0.5)
    assert telem.get("neck_pitch_deg") == pytest.approx(12.0, abs=0.5)
    assert telem.get("jaw_deg") == pytest.approx(30.0, abs=0.5)
    mesh = trimesh.load(io.BytesIO(resp.content), file_type="stl")
    assert len(mesh.faces) > 0, "Servo test STL has 0 faces"

    # Second request with 1-deg-equivalent value should hit LRU cache and return identical bytes & telemetry
    resp2 = _timed(
        "GET /api/trex_servo_test_stl (cache hit)",
        client.get,
        "/api/trex_servo_test_stl?edition=v18.2&neck_pitch=11.9&neck_yaw=18.2&jaw=29.9",
    )
    assert resp2.status_code == 200
    assert resp2.content == resp.content
    assert resp2.headers.get("X-Trex-Pose-Telemetry") == t_hdr

    for ed_url in (
        "/api/trex_servo_test_stl?edition=v18.2&neck_pitch=12&neck_yaw=18",
        "/api/trex_servo_test_stl?edition=v18.1&neck_pitch=12&neck_yaw=18",
        "/api/trex_servo_test_stl?edition=v17.0&neck_pitch=12&neck_yaw=18",
        "/api/trex_servo_test_stl?edition=utahraptor&neck_yaw=18",
        "/api/trex_servo_test_stl?edition=allosaurus&jaw=45",
        "/api/trex_servo_test_stl?edition=baby_hatchling&neck_yaw=18&neck_pitch=12&jaw=26",
        "/api/trex_servo_test_stl?edition=compact_m1&neck_pitch=12&neck_yaw=18",
        "/api/trex_servo_test_stl?edition=micro_m2&neck_pitch=12&neck_yaw=18",
    ):
        r_ed = _timed(f"GET {ed_url}", client.get, ed_url)
        assert r_ed.status_code == 200, f"{ed_url}: {r_ed.text}"
        assert len(r_ed.content) > 84, f"{ed_url}: expected binary STL (>84 bytes), got {len(r_ed.content)}"
        assert r_ed.headers.get("X-Trex-Pose-Telemetry"), f"{ed_url}: missing X-Trex-Pose-Telemetry header"
        m_ed = trimesh.load(io.BytesIO(r_ed.content), file_type="stl")
        assert len(m_ed.faces) > 0, f"{ed_url}: loaded STL has 0 faces"


def test_spec_v007_variants_pose_stl_and_tab_select(client: TestClient):
    """
    Verify /api/trex_pose_stl returns 200 OK + valid X-Trex-Pose-Telemetry across
    a sample of the 12 SPEC v007 zero-base-box articulated dinosaur variants
    (one per species), and verify tab selection + watertight mesh load.
    """
    sample_variants = (
        "trex_varB_intellisaurus_gimbal",
        "baby_varC_chubby_biomech",
        "utahraptor_varA_stalker_tendon",
        "allosaurus_varB_intellisaurus_hatchet",
    )
    for slug in sample_variants:
        url = f"/api/trex_pose_stl?phase=0.125&scale=1.0&mode=walk&edition={slug}"
        resp = _timed(f"GET {url}", client.get, url)
        assert resp.status_code == 200, f"{slug}: {resp.text}"
        assert len(resp.content) > 84, f"{slug}: expected binary STL (>84 bytes)"
        t_hdr = resp.headers.get("X-Trex-Pose-Telemetry")
        assert t_hdr, f"{slug}: missing X-Trex-Pose-Telemetry header"
        telem = json.loads(t_hdr)
        for k in ("l_hip_deg", "r_hip_deg", "neck_yaw_deg", "jaw_deg", "tail_yaw_deg"):
            assert k in telem, f"{slug}: missing telemetry key {k!r}"
        mesh = trimesh.load(io.BytesIO(resp.content), file_type="stl")
        assert len(mesh.faces) > 0, f"{slug}: loaded STL has 0 faces"

    # Verify selecting a variant tab loads its watertight mesh and restoring p1s-trex-walking-mech works
    r_sel = _timed(
        "POST /api/tabs/select (p1s-trex-varb-intellisaurus-gimbal)",
        client.post,
        "/api/tabs/select",
        json={"tab_id": "p1s-trex-varb-intellisaurus-gimbal"},
    )
    assert r_sel.status_code == 200, r_sel.text
    assert r_sel.json()["build"]["mesh_stats"]["is_watertight"] is True
    assert "SPEC v007" in r_sel.json()["build"]["design_title"]

    r_back = client.post("/api/tabs/select", json={"tab_id": "p1s-trex-walking-mech"})
    assert r_back.status_code == 200
    assert r_back.json()["active_tab_id"] == "p1s-trex-walking-mech"


def test_omni_posture_modes_and_servo_tail_pitch_hip_splay(client: TestClient):
    """
    Verify /api/trex_pose_stl returns 200 OK + valid X-Trex-Pose-Telemetry (with
    matching posture_mode) for mode=squat, mode=lie_down, mode=curl_ball,
    mode=omni_demo (and super_balance), and /api/trex_servo_test_stl with
    tail_pitch=25&hip_splay=14 returns 200 OK + valid STL.
    """
    for posture_mode in ("squat", "lie_down", "curl_ball", "omni_demo", "super_balance"):
        url = f"/api/trex_pose_stl?phase=0.25&scale=1.0&mode={posture_mode}&edition=v18.2"
        resp = _timed(f"GET {url}", client.get, url)
        assert resp.status_code == 200, f"mode={posture_mode}: {resp.text}"
        assert len(resp.content) > 84, f"mode={posture_mode}: expected binary STL (>84 bytes)"
        t_hdr = resp.headers.get("X-Trex-Pose-Telemetry")
        assert t_hdr, f"mode={posture_mode}: missing X-Trex-Pose-Telemetry header"
        telem = json.loads(t_hdr)
        assert telem.get("posture_mode") == posture_mode, (
            f"mode={posture_mode}: expected posture_mode={posture_mode!r}, got {telem.get('posture_mode')!r}"
        )
        mesh = trimesh.load(io.BytesIO(resp.content), file_type="stl")
        assert len(mesh.faces) > 0, f"mode={posture_mode}: loaded STL has 0 faces"

    # Also verify /api/trex_walk_telemetry accepts omni-posture mode
    t_resp = _timed(
        "GET /api/trex_walk_telemetry?mode=squat&edition=v18.2&frames=4",
        client.get,
        "/api/trex_walk_telemetry?mode=squat&edition=v18.2&frames=4",
    )
    assert t_resp.status_code == 200, t_resp.text
    t_data = t_resp.json()
    assert t_data["mode"] == "squat"
    assert len(t_data["frames"]) == 4
    assert t_data["frames"][0].get("posture_mode") == "squat"

    # Verify /api/trex_servo_test_stl accepts tail_pitch & hip_splay and returns valid STL
    s_url = "/api/trex_servo_test_stl?tail_pitch=25&hip_splay=14"
    s_resp = _timed(f"GET {s_url}", client.get, s_url)
    assert s_resp.status_code == 200, s_resp.text
    assert len(s_resp.content) > 84, f"Expected binary STL (>84 bytes), got {len(s_resp.content)}"
    s_hdr = s_resp.headers.get("X-Trex-Pose-Telemetry")
    assert s_hdr, "Expected X-Trex-Pose-Telemetry header on /api/trex_servo_test_stl"
    s_telem = json.loads(s_hdr)
    assert s_telem.get("tail_pitch_deg") == pytest.approx(25.0, abs=0.5)
    assert s_telem.get("l_hip_splay_deg") == pytest.approx(14.0, abs=0.5)
    assert s_telem.get("r_hip_splay_deg") == pytest.approx(14.0, abs=0.5)
    s_mesh = trimesh.load(io.BytesIO(s_resp.content), file_type="stl")
    assert len(s_mesh.faces) > 0, "Servo test STL with tail_pitch/hip_splay has 0 faces"

    # Ensure p1s-trex-walking-mech stays selected
    r_sel = client.post("/api/tabs/select", json={"tab_id": "p1s-trex-walking-mech"})
    assert r_sel.status_code == 200
    assert r_sel.json()["active_tab_id"] == "p1s-trex-walking-mech"


def test_spec_v009_sprint_and_eye_blink_endpoints(client: TestClient):
    """
    Verify SPEC v009 endpoints:
    - GET /api/trex_pose_stl?mode=sprint&edition=allosaurus returns 200 OK, valid STL,
      posture_mode == 'sprint', and sprint_pushoff_ext_deg > 0.
    - GET /api/trex_servo_test_stl?eye_blink=0.85&edition=v18.2 returns 200 OK + valid STL.
    """
    sprint_url = "/api/trex_pose_stl?phase=0.25&mode=sprint&edition=allosaurus"
    resp = _timed(f"GET {sprint_url}", client.get, sprint_url)
    assert resp.status_code == 200, resp.text
    assert len(resp.content) > 84, f"Expected binary STL (>84 bytes), got {len(resp.content)}"
    t_hdr = resp.headers.get("X-Trex-Pose-Telemetry")
    assert t_hdr, "Expected X-Trex-Pose-Telemetry header on sprint pose"
    telem = json.loads(t_hdr)
    assert telem.get("posture_mode") == "sprint", f"Expected posture_mode='sprint', got {telem.get('posture_mode')!r}"
    assert float(telem.get("sprint_pushoff_ext_deg", 0.0)) > 0.0, (
        f"Expected sprint_pushoff_ext_deg > 0, got {telem.get('sprint_pushoff_ext_deg')!r}"
    )
    mesh = trimesh.load(io.BytesIO(resp.content), file_type="stl")
    assert len(mesh.faces) > 0, "Sprint STL has 0 faces"

    blink_url = "/api/trex_servo_test_stl?eye_blink=0.85&edition=v18.2"
    b_resp = _timed(f"GET {blink_url}", client.get, blink_url)
    assert b_resp.status_code == 200, b_resp.text
    assert len(b_resp.content) > 84, f"Expected binary STL (>84 bytes), got {len(b_resp.content)}"
    assert b_resp.headers.get("X-Trex-Pose-Telemetry"), "Expected X-Trex-Pose-Telemetry header on eye_blink servo test"
    b_mesh = trimesh.load(io.BytesIO(b_resp.content), file_type="stl")
    assert len(b_mesh.faces) > 0, "Eye blink servo test STL has 0 faces"


