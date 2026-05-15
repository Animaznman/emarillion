"""
LocalStore - JSON file-based persistence layer.

Provides CRUD operations for characters, adversaries, combat sessions,
and story context entries, all stored as JSON files on disk.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


class LocalStore:
    """Thread-safe JSON file storage."""

    def __init__(self, storage_dir: str = "data"):
        self._base = Path(storage_dir)
        self._base.mkdir(parents=True, exist_ok=True)

    def _path(self, collection: str) -> Path:
        return self._base / f"{collection}.json"

    def _read(self, collection: str) -> list[dict[str, Any]]:
        path = self._path(collection)
        if not path.exists():
            return []
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, collection: str, data: list[dict[str, Any]]) -> None:
        path = self._path(collection)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)

    def _gen_id(self) -> str:
        return str(uuid.uuid4())

    # --- Characters ---

    def create_character(self, data: dict[str, Any]) -> dict[str, Any]:
        data["id"] = self._gen_id()
        now = datetime.utcnow()
        data["created_at"] = now
        data["updated_at"] = now
        items = self._read("characters")
        items.append(data)
        self._write("characters", items)
        return data

    def get_character(self, character_id: str) -> Optional[dict[str, Any]]:
        for item in self._read("characters"):
            if item["id"] == character_id:
                return item
        return None

    def list_characters(self) -> list[dict[str, Any]]:
        return self._read("characters")

    def update_character(self, character_id: str, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        items = self._read("characters")
        for i, item in enumerate(items):
            if item["id"] == character_id:
                item.update(updates)
                item["updated_at"] = datetime.utcnow()
                items[i] = item
                self._write("characters", items)
                return item
        return None

    def delete_character(self, character_id: str) -> bool:
        items = self._read("characters")
        before = len(items)
        items = [i for i in items if i["id"] != character_id]
        if len(items) < before:
            self._write("characters", items)
            return True
        return False

    # --- Adversaries ---

    def create_adversary(self, data: dict[str, Any]) -> dict[str, Any]:
        data["id"] = self._gen_id()
        now = datetime.utcnow()
        data["created_at"] = now
        data["updated_at"] = now
        items = self._read("adversaries")
        items.append(data)
        self._write("adversaries", items)
        return data

    def get_adversary(self, adversary_id: str) -> Optional[dict[str, Any]]:
        for item in self._read("adversaries"):
            if item["id"] == adversary_id:
                return item
        return None

    def list_adversaries(self) -> list[dict[str, Any]]:
        return self._read("adversaries")

    def update_adversary(self, adversary_id: str, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        items = self._read("adversaries")
        for i, item in enumerate(items):
            if item["id"] == adversary_id:
                item.update(updates)
                item["updated_at"] = datetime.utcnow()
                items[i] = item
                self._write("adversaries", items)
                return item
        return None

    def delete_adversary(self, adversary_id: str) -> bool:
        items = self._read("adversaries")
        before = len(items)
        items = [i for i in items if i["id"] != adversary_id]
        if len(items) < before:
            self._write("adversaries", items)
            return True
        return False

    # --- Combat Sessions ---

    def create_combat(self, data: dict[str, Any]) -> dict[str, Any]:
        data["id"] = self._gen_id()
        now = datetime.utcnow()
        data["created_at"] = now
        data["updated_at"] = now
        items = self._read("combats")
        items.append(data)
        self._write("combats", items)
        return data

    def get_combat(self, combat_id: str) -> Optional[dict[str, Any]]:
        for item in self._read("combats"):
            if item["id"] == combat_id:
                return item
        return None

    def list_combats(self) -> list[dict[str, Any]]:
        return self._read("combats")

    def update_combat(self, combat_id: str, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        items = self._read("combats")
        for i, item in enumerate(items):
            if item["id"] == combat_id:
                item.update(updates)
                item["updated_at"] = datetime.utcnow()
                items[i] = item
                self._write("combats", items)
                return item
        return None

    def delete_combat(self, combat_id: str) -> bool:
        items = self._read("combats")
        before = len(items)
        items = [i for i in items if i["id"] != combat_id]
        if len(items) < before:
            self._write("combats", items)
            return True
        return False

    # --- Story Context ---

    def create_context(self, data: dict[str, Any]) -> dict[str, Any]:
        data["id"] = self._gen_id()
        data["created_at"] = datetime.utcnow()
        items = self._read("context")
        items.append(data)
        self._write("context", items)
        return data

    def get_context(self, context_id: str) -> Optional[dict[str, Any]]:
        for item in self._read("context"):
            if item["id"] == context_id:
                return item
        return None

    def list_context(self, session_id: Optional[str] = None) -> list[dict[str, Any]]:
        items = self._read("context")
        if session_id:
            items = [i for i in items if i.get("session_id") == session_id]
        return items

    def update_context(self, context_id: str, updates: dict[str, Any]) -> Optional[dict[str, Any]]:
        items = self._read("context")
        for i, item in enumerate(items):
            if item["id"] == context_id:
                item.update(updates)
                items[i] = item
                self._write("context", items)
                return item
        return None

    def delete_context(self, context_id: str) -> bool:
        items = self._read("context")
        before = len(items)
        items = [i for i in items if i["id"] != context_id]
        if len(items) < before:
            self._write("context", items)
            return True
        return False

    def clear_context(self, session_id: Optional[str] = None) -> int:
        items = self._read("context")
        if session_id:
            items = [i for i in items if i.get("session_id") != session_id]
        else:
            items = []
        self._write("context", items)
        return len(items)
