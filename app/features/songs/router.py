from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.core.errors import NotFoundError, ConflictError, ValidationError
from .schemas import SongCreate, SongRead
from .repository import SongRepository
from .services import ItemService

router = APIRouter(prefix="/song", tags=["song"])


def get_service(db: Session = Depends(get_db)) -> ItemService:
    return ItemService(SongRepository(db))


@router.post("/", response_model=SongRead, status_code=201)
def create_item(payload: SongCreate, svc: ItemService = Depends(get_service)):
    try:
        return svc.create_item(payload)
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/{song_id}", response_model=SongRead)
def get_item(song_id: int, svc: ItemService = Depends(get_service)):
    try:
        return svc.get_item(song_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/", response_model=list[SongRead])
def list_items(
    q: str | None = None,
    limit: int = 20,
    offset: int = 0,
    svc: ItemService = Depends(get_service),
):
    return svc.list_items(q=q, limit=limit, offset=offset)


@router.put("/{song_id}", response_model=SongRead)
def update_item(
    song_id: int, payload: SongCreate, svc: ItemService = Depends(get_service)
):
    try:
        return svc.update_item(song_id, payload)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.delete("/{song_id}", status_code=204)
def delete_item(song_id: int, svc: ItemService = Depends(get_service)):
    try:
        svc.delete_item(song_id)
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
