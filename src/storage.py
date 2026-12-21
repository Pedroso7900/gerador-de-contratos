"""Local JSON persistence backed by Flet SharedPreferences."""

import json
import logging
from dataclasses import asdict

import flet as ft

from contracts import ContractRecord

log = logging.getLogger(f"app.{__name__}")
PREFIX = "truck_finance_contracts."
SCHEMA_VERSION = 1


class Storage:
    def __init__(self):
        self._prefs = ft.SharedPreferences()

    async def load(self) -> tuple[list[ContractRecord], str]:
        version = await self._prefs.get(PREFIX + "version")
        if version is None:
            await self._prefs.set(PREFIX + "version", SCHEMA_VERSION)
        elif int(version) < SCHEMA_VERSION:
            log.info("Migrating local contract data from schema %s", version)
            await self._prefs.set(PREFIX + "version", SCHEMA_VERSION)

        raw_records = await self._prefs.get(PREFIX + "records")
        records = [ContractRecord(**item) for item in json.loads(raw_records or "[]")]
        selected = await self._prefs.get(PREFIX + "template")
        return records, str(selected or "template_1")

    async def save_records(self, records: list[ContractRecord]) -> None:
        await self._prefs.set(
            PREFIX + "records",
            json.dumps([asdict(record) for record in records], ensure_ascii=False),
        )

    async def save_template(self, template_id: str) -> None:
        await self._prefs.set(PREFIX + "template", template_id)
