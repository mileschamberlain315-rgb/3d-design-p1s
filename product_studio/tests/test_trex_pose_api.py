"""Tests for `/api/trex_pose_stl` LRU-cached 3D walking frame endpoint."""

from __future__ import annotations

import pathlib
import sys

from fastapi.testclient import TestClient

STUDIO_DIR = str(pathlib.Path(__file__).resolve().parents[1])
if STUDIO_DIR not in sys.path:
    sys.path.insert(0, STUDIO_DIR)

from app.main import app  # noqa: E402


def test_trex_pose_stl_returns_binary_stl_and_caches():
    client = TestClient(app)
    r1 = client.get("/api/trex_pose_stl?phase=0.0&scale=1.0")
    assert r1.status_code == 200
    assert len(r1.content) > 1000
    assert r1.headers["content-type"] == "application/octet-stream"

    # Second hit should return identical cached bytes
    r2 = client.get("/api/trex_pose_stl?phase=0.0&scale=1.0")
    assert r2.status_code == 200
    assert r2.content == r1.content

    # Different scale should be keyed separately (not return cached 1.0x bytes)
    r3 = client.get("/api/trex_pose_stl?phase=0.0&scale=0.5")
    assert r3.status_code == 200
    assert len(r3.content) > 1000
    assert r3.content != r1.content
