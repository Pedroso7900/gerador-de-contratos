"""Observable state and actions shared by the screens."""

import logging
import flet as ft

from contracts import ContractRecord
from storage import Storage

log = logging.getLogger(f"app.{__name__}")
StateContext = ft.create_context(None)


@ft.observable
class AppState:
    def __init__(self, storage: Storage, file_picker: ft.FilePicker):
        self._storage = storage
        self._file_picker = file_picker
        self.status = "loading"
        self.records: list[ContractRecord] = []
        self.selected_template = "template_1"

    async def load(self) -> None:
        self.status = "loading"
        try:
            self.records, self.selected_template = await self._storage.load()
            self.status = "ready"
        except Exception:
            log.exception("Could not load saved contracts")
            self.status = "error"

    async def add_record(self, record: ContractRecord) -> None:
        if any(item.record_id.casefold() == record.record_id.casefold() for item in self.records):
            raise ValueError("Este ID já existe no banco de dados.")
        self.records = [*self.records, record]
        await self._storage.save_records(self.records)

    async def remove_record(self, record_id: str) -> bool:
        updated = [item for item in self.records if item.record_id.casefold() != record_id.strip().casefold()]
        if len(updated) == len(self.records):
            return False
        self.records = updated
        await self._storage.save_records(self.records)
        return True

    async def set_template(self, template_id: str) -> None:
        self.selected_template = template_id
        await self._storage.save_template(template_id)

    async def save_document(self, file_name: str, content: bytes) -> str | None:
        return await self._file_picker.save_file(
            dialog_title="Salvar contrato DOCX",
            file_name=file_name,
            allowed_extensions=["docx"],
            src_bytes=content,
        )

    def record_by_id(self, record_id: str) -> ContractRecord | None:
        return next((item for item in self.records if item.record_id.casefold() == record_id.casefold()), None)
