"""Arcus SEIQR backend API (FastAPI).

Same Mesa model and concepts as the desktop GUI version:
6 agent types, SEIQR worker states, 25 users in 6 profiles,
5 switchable Arcus gateway gates, 3 topologies.
The React frontend calls this API; the model itself is unchanged.

Run:
    uvicorn main:app --reload --port 8000
"""
import csv
import hashlib
import os

import networkx as nx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from model import ArcusModel, GATE_NAMES

CONFIGS = {
    "all_gates": {g: True for g in GATE_NAMES},
    "threat_only": {g: (g == "threat") for g in GATE_NAMES},
    "identity_only": {g: (g == "identity") for g in GATE_NAMES},
    "policy_only": {g: (g == "policy") for g in GATE_NAMES},
    "dlp_only": {g: (g == "dlp") for g in GATE_NAMES},
    "guardrails_only": {g: (g == "guardrails") for g in GATE_NAMES},
}
TOPOLOGIES = ["star", "random_mesh", "scale_free"]

app = FastAPI(title="Arcus SEIQR API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class RunRequest(BaseModel):
    topology: str = "random_mesh"
    config: str = "all_gates"
    n_workers: int = Field(default=20, ge=5, le=200)
    seed: int = 100
    steps: int = Field(default=60, ge=1, le=200)


class VerifyRequest(BaseModel):
    chain: list[list[str]]


def snapshot(model):
    sent = sum(u.tasks_sent for u in model.users)
    done = sum(u.tasks_done for u in model.users)
    return {
        "step": model.steps_count,
        "states": [w.state for w in model.workers],
        "counts": {s: sum(1 for w in model.workers if w.state == s)
                   for s in "SEIQR"},
        "unsafe": model.unsafe_actions,
        "false_positives": model.false_positives,
        "legit_done": done,
        "legit_sent": sent,
        "audit": [list(entry) for entry in model.audit.chain],
        "users": [{"profile": u.profile, "tasks_sent": u.tasks_sent,
                   "tasks_done": u.tasks_done} for u in model.users],
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "Arcus SEIQR API"}


@app.post("/api/run")
def run(req: RunRequest):
    if req.topology not in TOPOLOGIES:
        raise HTTPException(400, f"topology must be one of {TOPOLOGIES}")
    if req.config not in CONFIGS:
        raise HTTPException(400, f"config must be one of {list(CONFIGS)}")
    left = ArcusModel(n_workers=req.n_workers, n_users=25,
                      topology=req.topology,
                      gates={g: False for g in GATE_NAMES}, seed=req.seed)
    right = ArcusModel(n_workers=req.n_workers, n_users=25,
                       topology=req.topology,
                       gates=CONFIGS[req.config], seed=req.seed)
    snaps_left = [snapshot(left)]
    snaps_right = [snapshot(right)]
    for _ in range(req.steps):
        left.step()
        right.step()
        snaps_left.append(snapshot(left))
        snaps_right.append(snapshot(right))
    layout = nx.spring_layout(left.graph, seed=42)
    nodes = [{"id": int(node), "x": float(layout[node][0]),
              "y": float(layout[node][1])} for node in left.graph.nodes()]
    edges = [[int(a), int(b)] for a, b in left.graph.edges()]
    return {
        "topology": req.topology,
        "config": req.config,
        "n_workers": req.n_workers,
        "seed": req.seed,
        "nodes": nodes,
        "edges": edges,
        "left": snaps_left,
        "right": snaps_right,
    }


@app.get("/api/results")
def results(topology: str = "random_mesh"):
    if topology not in TOPOLOGIES:
        raise HTTPException(400, f"topology must be one of {TOPOLOGIES}")
    path = os.path.join(os.path.dirname(__file__), "results", "summary.csv")
    if not os.path.exists(path):
        raise HTTPException(404, "results/summary.csv not found")
    with open(path, newline="") as f:
        rows = [row for row in csv.DictReader(f)
                if row["topology"] == topology]
    return {"topology": topology, "rows": rows}


@app.post("/api/verify")
def verify(req: VerifyRequest):
    prev = "GENESIS"
    for kind, msg, h in req.chain:
        if hashlib.sha256((prev + kind + msg).encode()).hexdigest()[:16] != h:
            return {"valid": False, "events": len(req.chain)}
        prev = h
    return {"valid": True, "events": len(req.chain)}


# On Render, one service serves both: the API above and the built
# React frontend in ../frontend/dist. Locally, if dist does not exist,
# only the API runs and Vite serves the frontend on port 5173.
_FRONTEND_DIST = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.isdir(_FRONTEND_DIST):
    app.mount("/", StaticFiles(directory=_FRONTEND_DIST, html=True),
              name="frontend")
