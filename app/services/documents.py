"""Upload validation, storage, text extraction, and conversion into Claude content blocks."""
import base64
import hashlib
import io
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile

from ..config import get_settings
from ..models import Document

settings = get_settings()

IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp", "image/gif"}
PDF_TYPES = {"application/pdf"}
DOCX_TYPES = {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
TEXT_TYPES = {"text/plain", "text/markdown", "text/csv"}

EXT_TO_TYPE = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
    ".gif": "image/gif", ".pdf": "application/pdf", ".txt": "text/plain", ".md": "text/markdown",
    ".csv": "text/csv",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}

# Claude API limits: ~5 MB per image, ~32 MB per request. Keep headroom for base64 (+33%).
MAX_IMAGE_BYTES_FOR_MODEL = 3_500_000
MAX_TOTAL_BINARY_FOR_MODEL = 20_000_000
MAX_TEXT_CHARS_PER_DOC = 60_000


def _sniff_type(upload: UploadFile, head: bytes) -> str:
    if head.startswith(b"%PDF"):
        return "application/pdf"
    if head.startswith(b"\x89PNG"):
        return "image/png"
    if head[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "image/webp"
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    ext = Path(upload.filename or "").suffix.lower()
    return EXT_TO_TYPE.get(ext, upload.content_type or "application/octet-stream")


def _kind(content_type: str) -> str:
    if content_type in IMAGE_TYPES:
        return "image"
    if content_type in PDF_TYPES:
        return "pdf"
    if content_type in DOCX_TYPES:
        return "docx"
    if content_type in TEXT_TYPES:
        return "text"
    raise HTTPException(
        status_code=415,
        detail="Unsupported file type. Upload PDF, DOCX, TXT, or an image (PNG, JPG, WEBP, GIF).",
    )


def extract_text(data: bytes, kind: str) -> str:
    """Best-effort text for search, chat context and export. Scans and photos are read by Claude's vision."""
    try:
        if kind == "pdf":
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(data))
            pages = [(p.extract_text() or "").strip() for p in reader.pages[:200]]
            return "\n\n".join(f"[Page {i + 1}]\n{t}" for i, t in enumerate(pages) if t)[:MAX_TEXT_CHARS_PER_DOC]
        if kind == "docx":
            import docx

            d = docx.Document(io.BytesIO(data))
            return "\n".join(p.text for p in d.paragraphs if p.text.strip())[:MAX_TEXT_CHARS_PER_DOC]
        if kind == "text":
            return data.decode("utf-8", errors="replace")[:MAX_TEXT_CHARS_PER_DOC]
    except Exception:  # corrupt or encrypted files: Claude may still read the binary
        return ""
    return ""


async def save_upload(upload: UploadFile, owner_id: int, matter_id: int) -> Document:
    data = await upload.read()
    limit = settings.max_upload_mb * 1024 * 1024
    if not data:
        raise HTTPException(status_code=400, detail="The file is empty.")
    if len(data) > limit:
        raise HTTPException(status_code=413, detail=f"File is larger than {settings.max_upload_mb} MB.")

    content_type = _sniff_type(upload, data[:16])
    kind = _kind(content_type)
    folder = Path(settings.upload_dir) / str(owner_id) / str(matter_id)
    folder.mkdir(parents=True, exist_ok=True)
    suffix = Path(upload.filename or "").suffix.lower()[:10]
    path = folder / f"{uuid.uuid4().hex}{suffix}"
    path.write_bytes(data)

    safe_name = Path(upload.filename or "upload").name[:200]
    return Document(
        matter_id=matter_id,
        filename=safe_name,
        content_type=content_type,
        kind=kind,
        size_bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(),
        storage_path=str(path),
        extracted_text=extract_text(data, kind),
    )


def _shrink_image(data: bytes) -> tuple[bytes, str] | None:
    """Downscale large photos/screenshots so they fit the model's per-image limit."""
    try:
        from PIL import Image

        img = Image.open(io.BytesIO(data))
        img.thumbnail((2000, 2000))
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        out = io.BytesIO()
        img.save(out, format="JPEG", quality=85)
        return out.getvalue(), "image/jpeg"
    except Exception:
        return None


def to_content_blocks(documents: list[Document]) -> list[dict]:
    """Turn stored documents into Claude message blocks: native PDF/image where possible, else text."""
    blocks: list[dict] = []
    budget = MAX_TOTAL_BINARY_FOR_MODEL
    for i, doc in enumerate(documents, start=1):
        label = f"Document {i}: {doc.filename} ({doc.kind})"
        try:
            data = Path(doc.storage_path).read_bytes()
        except FileNotFoundError:
            continue

        if doc.kind == "image":
            media_type = doc.content_type
            if len(data) > MAX_IMAGE_BYTES_FOR_MODEL:
                shrunk = _shrink_image(data)
                if shrunk:
                    data, media_type = shrunk
            if len(data) <= MAX_IMAGE_BYTES_FOR_MODEL and len(data) <= budget:
                budget -= len(data)
                blocks.append({"type": "text", "text": f"<<{label}>>"})
                blocks.append({
                    "type": "image",
                    "source": {"type": "base64", "media_type": media_type, "data": base64.b64encode(data).decode()},
                })
            else:
                blocks.append({"type": "text", "text": f"<<{label}: image too large to attach, skipped>>"})
            continue

        if doc.kind == "pdf" and len(data) <= budget:
            budget -= len(data)
            blocks.append({"type": "text", "text": f"<<{label}>>"})
            blocks.append({
                "type": "document",
                "source": {"type": "base64", "media_type": "application/pdf", "data": base64.b64encode(data).decode()},
                "title": doc.filename,
            })
            continue

        text = doc.extracted_text or "(no extractable text)"
        blocks.append({"type": "text", "text": f"<<{label}>>\n<document_text>\n{text}\n</document_text>"})
    return blocks
