"""Scan CRUD and report downloads."""

import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session, joinedload

from app.config import get_settings
from app.database import get_db
from app.models import Finding, Scan
from app.schemas import FindingOut, ScanCreate, ScanOut, ScanSummary
from app.services.git_service import CloneError, clone_github_repo
from app.services.report_service import build_json_report, build_pdf_report, scan_to_public_dict
from app.services.scanner_service import run_all_scanners
from app.services.secret_scanner import redact_embedded_credentials
from app.utils.file_utils import directory_size_bytes
from app.utils.validators import repo_name_from_url, validate_github_repo_url

logger = logging.getLogger(__name__)
router = APIRouter()


def _friendly_error(exc: Exception) -> str:
    """Do not leak stack traces or internal paths to clients."""
    return "Something went wrong while processing your scan. Please try again later."


def _scan_to_schema(scan: Scan) -> ScanOut:
    findings = [
        FindingOut(
            id=f"finding-{f.id}",
            tool=f.tool,
            severity=f.severity,  # type: ignore[arg-type]
            title=f.title,
            description=f.description,
            file_path=f.file_path,
            line_number=f.line_number,
            recommendation=f.recommendation,
        )
        for f in scan.findings
    ]
    return ScanOut(
        id=scan.id,
        repo_url=scan.repo_url,
        repo_name=scan.repo_name,
        security_score=scan.security_score,
        total_findings=scan.total_findings,
        critical_count=scan.critical_count,
        high_count=scan.high_count,
        medium_count=scan.medium_count,
        low_count=scan.low_count,
        created_at=scan.created_at,
        findings=findings,
    )


def _normalize_severity(value: object) -> str:
    """Keep only valid FindingOut severities."""
    u = str(value or "LOW").upper()
    return u if u in ("CRITICAL", "HIGH", "MEDIUM", "LOW") else "LOW"


def _get_scan(scan_id: int, db: Session) -> Scan | None:
    return (
        db.query(Scan).options(joinedload(Scan.findings)).filter(Scan.id == scan_id).first()
    )


@router.post("/scans", response_model=ScanOut)
def create_scan(payload: ScanCreate, db: Session = Depends(get_db)):
    ok, err = validate_github_repo_url(payload.repo_url)
    if not ok:
        raise HTTPException(status_code=400, detail=err or "Invalid repository URL.")

    repo_url = payload.repo_url.strip()
    repo_name = repo_name_from_url(repo_url)
    settings = get_settings()

    def _size_guard(path):
        sz = directory_size_bytes(path)
        if sz > settings.max_repo_size_bytes:
            raise CloneError(
                "Repository content exceeds the maximum allowed size for scanning in this deployment."
            )

    tmp_handle = None
    try:
        repo_path, tmp_handle = clone_github_repo(repo_url, on_size_check=_size_guard)
        result = run_all_scanners(repo_path)
    except CloneError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.exception("Scan failed")
        raise HTTPException(status_code=500, detail=_friendly_error(e)) from e
    finally:
        if tmp_handle is not None:
            tmp_handle.cleanup()

    findings_raw = result["findings"]
    scan = Scan(
        repo_url=repo_url,
        repo_name=repo_name,
        security_score=result["security_score"],
        total_findings=result["total_findings"],
        critical_count=result["critical_count"],
        high_count=result["high_count"],
        medium_count=result["medium_count"],
        low_count=result["low_count"],
        created_at=datetime.now(timezone.utc),
    )
    db.add(scan)
    db.flush()

    for raw in findings_raw:
        desc = redact_embedded_credentials(str(raw.get("description", "") or ""))
        rec = redact_embedded_credentials(str(raw.get("recommendation", "") or ""))
        db.add(
            Finding(
                scan_id=scan.id,
                tool=raw.get("tool", "Unknown"),
                severity=_normalize_severity(raw.get("severity", "LOW"))[:32],
                title=str(raw.get("title", "Finding"))[:512],
                description=desc,
                file_path=str(raw.get("file_path", "") or ""),
                line_number=raw.get("line_number"),
                recommendation=rec,
            )
        )

    db.commit()
    db.refresh(scan)
    scan = _get_scan(scan.id, db) or scan
    return _scan_to_schema(scan)


@router.get("/scans", response_model=list[ScanSummary])
def list_scans(db: Session = Depends(get_db)):
    scans = db.query(Scan).order_by(Scan.created_at.desc()).all()
    return scans


@router.get("/scans/{scan_id}", response_model=ScanOut)
def get_scan(scan_id: int, db: Session = Depends(get_db)):
    scan = _get_scan(scan_id, db)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found.")
    return _scan_to_schema(scan)


@router.get("/scans/{scan_id}/report/json")
def download_json(scan_id: int, db: Session = Depends(get_db)):
    scan = _get_scan(scan_id, db)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found.")
    data = scan_to_public_dict(scan, scan.findings)
    body = build_json_report(data)
    return Response(
        content=body,
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="securedeploy-scan-{scan_id}.json"'},
    )


@router.get("/scans/{scan_id}/report/pdf")
def download_pdf(scan_id: int, db: Session = Depends(get_db)):
    scan = _get_scan(scan_id, db)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found.")
    data = scan_to_public_dict(scan, scan.findings)
    try:
        pdf_bytes = build_pdf_report(data)
    except Exception as e:
        logger.exception("PDF generation failed")
        raise HTTPException(status_code=500, detail=_friendly_error(e)) from e
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="securedeploy-scan-{scan_id}.pdf"'},
    )
