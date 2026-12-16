"""Runs repeatable latency & structural coverage benchmarks against the live FastAPI + OWL ITS."""

from __future__ import annotations

import asyncio
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import httpx

from app.main import app, engine

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)


async def measure_endpoint(client: httpx.AsyncClient, method: str, path: str, payload: dict | None = None, runs: int = 20) -> float:
    latencies = []
    for _ in range(runs):
        t0 = time.perf_counter()
        if method == "GET":
            resp = await client.get(path)
        else:
            resp = await client.post(path, json=payload)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        assert resp.status_code == 200, f"Unexpected status {resp.status_code} on {path}"
        latencies.append(elapsed_ms)
    return round(sum(latencies) / len(latencies), 3)


async def main() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        await client.post("/api/reset/bench-user")
        results = [
            {"label": "GET /api/health", "avg_ms": await measure_endpoint(client, "GET", "/api/health")},
            {"label": "GET /api/topics", "avg_ms": await measure_endpoint(client, "GET", "/api/topics")},
            {"label": "GET /api/topics/{id}/items", "avg_ms": await measure_endpoint(client, "GET", "/api/topics/Topic_ForLoops/items")},
            {"label": "POST /api/submit (Misconception)", "avg_ms": await measure_endpoint(client, "POST", "/api/submit", {"learner_id": "bench-user", "item_id": "Item_For_1", "selected_option": "A"})},
            {"label": "POST /api/hint (Progressive)", "avg_ms": await measure_endpoint(client, "POST", "/api/hint", {"learner_id": "bench-user", "item_id": "Item_For_1"})},
            {"label": "GET /api/ontology/summary (SPARQL)", "avg_ms": await measure_endpoint(client, "GET", "/api/ontology/summary")},
        ]

    summary = engine.run_sparql_summary()
    metrics = {
        "endpoint_latencies_ms": results,
        "ontology_counts": {
            "classes": summary["classes_count"],
            "object_properties": summary["object_properties_count"],
            "data_properties": summary["data_properties_count"],
            "individuals": summary["individuals_count"],
            "topics": summary["topics_count"],
            "misconceptions": summary["misconceptions_count"],
            "items": summary["items_count"],
        },
    }
    out = DOCS_DIR / "benchmark_metrics.json"
    out.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
