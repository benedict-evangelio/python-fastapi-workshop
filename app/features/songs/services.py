from sqlalchemy.exc import IntegrityError
from .repository import SongRepository
from app.core.errors import NotFoundError, ConflictError, ValidationError
from .schemas import SongCreate
from .models import Song


class ItemService:
    """Business rules & orchestration (no SQL here)."""

    def __init__(self, repo: SongRepository):
        self.repo = repo

    def create_item(self, payload: SongCreate) -> Song:
        # Example domain rule: enforce unique name with friendly error
        try:
            return self.repo.create(
                name=payload.name,
                genre=payload.genre,
                length=payload.length,
            )
        except IntegrityError:
            raise ConflictError("Item name must be unique")

    def get_item(self, song_id: int) -> Song:
        obj = self.repo.get(song_id)
        if not obj:
            raise NotFoundError("Item not found")
        return obj

    def list_items(self, *, q: str | None, limit: int, offset: int):
        return self.repo.list(q=q, limit=limit, offset=offset)

    def update_item(self, song_id: int, payload: SongCreate) -> Song:
        try:
            obj = self.repo.update(
                song_id,
                name=payload.name,
                genre=payload.genre,
                length=payload.length,
            )
        except IntegrityError:
            raise ConflictError("Item name must be unique")
        if not obj:
            raise NotFoundError("Item not found")
        return obj

    def delete_item(self, song_id: int) -> None:
        ok = self.repo.delete(song_id)
        if not ok:
            raise NotFoundError("Item not found")
