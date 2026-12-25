"""Research notebook CRUD and export."""
from __future__ import annotations

import json
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response

from app.api.schemas import ExperimentIn
from app.services.experiments import ExperimentStore, to_csv

router = APIRouter(prefix="/api/experiments", tags=["experiments"])


def workspace_key(x_workspace_key: Annotated[str, Header(min_length=16, max_length=128)]) -> str:
    return x_workspace_key


def store(request: Request) -> ExperimentStore:
    return request.app.state.store


Key = Annotated[str, Depends(workspace_key)]
Store = Annotated[ExperimentStore, Depends(store)]


@router.get("")
def list_experiments(key: Key, db: Store) -> list[dict]:
    return db.list(key)


@router.post("", status_code=201)
def create_experiment(body: ExperimentIn, key: Key, db: Store) -> dict:
    return db.create(key, body.title, body.category, body.notes, body.data)


@router.get("/export")
def export_experiments(key: Key, db: Store, format: Literal["csv", "json"] = "json") -> Response:
    records = db.list(key)
    body = to_csv(records) if format == "csv" else json.dumps(records, indent=2)
    media = "text/csv" if format == "csv" else "application/json"
    return Response(body, media_type=media,
                    headers={"Content-Disposition": f'attachment; filename="qlab-experiments.{format}"'})


@router.delete("/{experiment_id}", status_code=204)
def delete_experiment(experiment_id: str, key: Key, db: Store) -> Response:
    if not db.delete(key, experiment_id):
        raise HTTPException(status_code=404, detail="Experiment not found")
    return Response(status_code=204)
