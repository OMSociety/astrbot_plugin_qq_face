"""Inbound QQ face annotation that preserves component order."""

from __future__ import annotations

from typing import Any

from astrbot.api.message_components import (
    At,
    Face,
    File,
    Image,
    Plain,
    Record,
    Reply,
    Video,
)

from .models import FaceCatalog

_MEDIA_PLACEHOLDERS: tuple[tuple[type, str], ...] = (
    (Image, "[图片]"),
    (Record, "[语音]"),
    (Video, "[视频]"),
    (File, "[文件]"),
    (Reply, "[引用]"),
)


def annotate_incoming_faces(event: Any, catalog: FaceCatalog) -> bool:
    """Rewrite message_str with face names, host @ segments, and media markers."""
    chain = getattr(event.message_obj, "message", None) or []
    if not any(isinstance(component, Face) for component in chain):
        return False
    text = "".join(
        part for part in (_part_text(component, catalog) for component in chain) if part
    ).strip()
    if not text:
        return False
    event.message_str = text
    return True


def _part_text(component: Any, catalog: FaceCatalog) -> str:
    """Render one chain component as its message_str fragment."""
    if isinstance(component, Plain):
        return component.text
    if isinstance(component, At):
        # Same shape the aiocqhttp adapter writes into message_str, so the model
        # sees one @ convention on every inbound message.
        qq = str(component.qq)
        return f" @{component.name or qq}({qq}) "
    if isinstance(component, Face):
        if component.id is None:
            return ""
        face = catalog.get(int(component.id))
        label = face.name if face is not None else f"ID {component.id}"
        return f"[QQ表情:{label}]"
    for component_type, placeholder in _MEDIA_PLACEHOLDERS:
        if isinstance(component, component_type):
            return placeholder
    return ""
