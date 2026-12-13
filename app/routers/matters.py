from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, Response, UploadFile
from fastapi.responses import PlainTextResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..models import Analysis, Document, Matter, Message, User
from ..schemas import (
    AnalysisOut, ChatIn, DocumentOut, MatterIn, MatterOut, MatterPatch, MatterSummary, MessageOut,
)
from ..security import analysis_limiter, get_current_user, require_same_origin_header
from ..services import analysis as analysis_service
from ..services.documents import save_upload
from ..services.export import analysis_to_markdown
from ..services.llm import LLMError

router = APIRouter(prefix="/api", tags=["matters"], dependencies=[Depends(require_same_origin_header)])
settings = get_settings()


def _doc_out(d: Document) -> DocumentOut:
    out = DocumentOut.model_validate(d)
    out.has_text = bool(d.extracted_text)
    return out


def _matter_out(m: Matter) -> MatterOut:
    return MatterOut(
        id=m.id, title=m.title, side=m.side, state=m.state, status=m.status, updated_at=m.updated_at,
        court_level=m.court_level, offence_date=m.offence_date, narrative=m.narrative, created_at=m.created_at,
        documents=[_doc_out(d) for d in m.documents],
        latest_analysis=AnalysisOut.model_validate(m.latest_done) if m.latest_done else None,
        active_job=AnalysisOut.model_validate(m.active_job) if m.active_job else None,
        messages=[MessageOut.model_validate(x) for x in m.messages],
    )


def get_owned_matter(matter_id: int, user: User, db: Session) -> Matter:
    matter = db.get(Matter, matter_id)
    if not matter or matter.owner_id != user.id:  # same response for "missing" and "not yours"
        raise HTTPException(status_code=404, detail="Matter not found.")
    return matter


@router.get("/matters", response_model=list[MatterSummary])
def list_matters(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Matter).where(Matter.owner_id == user.id).order_by(Matter.updated_at.desc())).all()


@router.post("/matters", response_model=MatterOut, status_code=201)
def create_matter(body: MatterIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    matter = Matter(owner_id=user.id, **body.model_dump())
    db.add(matter)
    db.commit()
    db.refresh(matter)
    return _matter_out(matter)


@router.get("/matters/{matter_id}", response_model=MatterOut)
def get_matter(matter_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _matter_out(get_owned_matter(matter_id, user, db))


@router.patch("/matters/{matter_id}", response_model=MatterOut)
def update_matter(matter_id: int, body: MatterPatch, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    matter = get_owned_matter(matter_id, user, db)
    for key, value in body.model_dump(exclude_none=True).items():
        setattr(matter, key, value)
    db.commit()
    db.refresh(matter)
    return _matter_out(matter)


@router.delete("/matters/{matter_id}", status_code=204)
def delete_matter(matter_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    matter = get_owned_matter(matter_id, user, db)
    for d in matter.documents:
        Path(d.storage_path).unlink(missing_ok=True)
    db.delete(matter)
    db.commit()


@router.post("/matters/{matter_id}/documents", response_model=list[DocumentOut], status_code=201)
async def upload_documents(matter_id: int, files: list[UploadFile] = File(...),
                           user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    matter = get_owned_matter(matter_id, user, db)
    if len(matter.documents) + len(files) > settings.max_files_per_matter:
        raise HTTPException(status_code=400, detail=f"A matter can hold up to {settings.max_files_per_matter} files.")
    saved = []
    for f in files:
        doc = await save_upload(f, user.id, matter.id)
        db.add(doc)
        saved.append(doc)
    db.commit()
    return [_doc_out(d) for d in saved]


@router.delete("/documents/{doc_id}", status_code=204)
def delete_document(doc_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.get(Document, doc_id)
    if not doc or doc.matter.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found.")
    Path(doc.storage_path).unlink(missing_ok=True)
    db.delete(doc)
    db.commit()


@router.post("/matters/{matter_id}/analyses", response_model=AnalysisOut, status_code=202)
def analyse(matter_id: int, background: BackgroundTasks, response: Response,
            user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Starts an analysis. By default it runs as a background job: poll GET /api/analyses/{id} until
    status is "done" or "failed". A full analysis with research takes about 1 to 3 minutes."""
    matter = get_owned_matter(matter_id, user, db)
    if not matter.narrative.strip() and not matter.documents:
        raise HTTPException(status_code=400, detail="Add the case details or upload at least one document first.")

    running = matter.active_job
    if running and analysis_service.expire_if_stale(running):
        db.commit()
        running = None
    if running:  # don't start a second job for the same matter
        response.status_code = 200
        return running

    analysis_limiter.check(f"an:{user.id}")
    job = analysis_service.new_analysis(matter)
    db.add(job)
    db.commit()
    db.refresh(job)

    if settings.analysis_background:
        background.add_task(analysis_service.run_job, job.id)
        return job

    # Inline mode (hosts without thread support): run now and return the finished result.
    analysis_service.run_job(job.id)
    db.refresh(job)
    response.status_code = 201 if job.status == "done" else 502
    return job


@router.get("/analyses/{analysis_id}", response_model=AnalysisOut)
def get_analysis(analysis_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Poll this for job status: pending -> running -> done | failed (see `error`)."""
    analysis = db.get(Analysis, analysis_id)
    if not analysis or analysis.matter.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    if analysis_service.expire_if_stale(analysis):
        db.commit()
    return analysis


@router.get("/matters/{matter_id}/analyses", response_model=list[AnalysisOut])
def list_analyses(matter_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_owned_matter(matter_id, user, db).analyses


@router.post("/matters/{matter_id}/chat", response_model=list[MessageOut])
def chat(matter_id: int, body: ChatIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    analysis_limiter.check(f"chat:{user.id}")
    matter = get_owned_matter(matter_id, user, db)
    try:
        answer, sources, model = analysis_service.run_chat(matter, body.question.strip())
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    q = Message(matter_id=matter.id, role="user", content=body.question.strip())
    a = Message(matter_id=matter.id, role="assistant", content=answer, sources=sources, model=model)
    db.add_all([q, a])
    db.commit()
    return [MessageOut.model_validate(q), MessageOut.model_validate(a)]


@router.get("/matters/{matter_id}/export.md", response_class=PlainTextResponse)
def export_markdown(matter_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    matter = get_owned_matter(matter_id, user, db)
    latest = matter.latest_done
    if not latest:
        raise HTTPException(status_code=404, detail="Run an analysis first.")
    md = analysis_to_markdown(matter, latest)
    filename = f"case-brief-{matter.id}-v{latest.version}.md"
    return PlainTextResponse(md, media_type="text/markdown; charset=utf-8",
                             headers={"Content-Disposition": f'attachment; filename="{filename}"'})
