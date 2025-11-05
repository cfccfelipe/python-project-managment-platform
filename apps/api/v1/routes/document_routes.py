"""Document routes for the Project Management Platform API."""

import json
from collections.abc import Generator
from io import BytesIO
from typing import Annotated
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Response,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from apps.api.v1.dependencies import get_current_user
from apps.api.v1.schemas.document import (
    DocumentListResponseDTO,
    DocumentResponseDTO,
    DocumentUploadDTO,
)
from core.domain.document_domain import Document
from core.domain.user_domain import User
from infra.db.pg_database import session_factory
from infra.services.document_service import get_document_service

router = APIRouter()


# 🔹 Session dependency
def get_db() -> Generator[Session, None, None]:
    """Instance db."""
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


@router.post(
    "/project/{project_id}/documents",
    response_model=DocumentResponseDTO,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    project_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
    file: UploadFile | None = None,
    filename: str = Form(...),
    description: str | None = Form(None),
    image_url: str | None = Form(None),
    phase_id: int | None = Form(None),
    priority_id: int | None = Form(None),
    filetype_id: int | None = Form(None),
    storage_id: int | None = Form(None),
    custom_properties: str = Form("{}"),
) -> DocumentResponseDTO:
    """Upload a new document to a project."""
    try:
        if file is None:
            file = File(...)
        dto = DocumentUploadDTO(
            filename=filename,
            image_url=image_url,
            description=description,
            phase_id=phase_id,
            priority_id=priority_id,
            filetype_id=filetype_id,
            storage_id=storage_id,
            custom_properties=json.loads(custom_properties),
        )
    except Exception as err:
        raise HTTPException(
            status_code=400, detail="Invalid custom_properties format"
        ) from err

    service = get_document_service(db)
    file_bytes = BytesIO(await file.read())

    document = Document(
        project_id=project_id,
        filename=dto.filename,
        description=dto.description,
        phase_id=dto.phase_id,
        priority_id=dto.priority_id,
        filetype_id=dto.filetype_id,
        storage_id=dto.storage_id,
        uploaded_by=user.user_id,
        custom_properties=dto.custom_properties,
    )

    # ✅ Ejecutar la carga
    persisted = service.upload.execute(document, file_bytes, user.user_id)

    # ✅ Confirmar persistencia
    db.commit()

    # ✅ Validar con DTO usando el objeto persistido
    return DocumentResponseDTO.model_validate(persisted.__dict__)


# 🔹 List documents
@router.get(
    "/project/{project_id}/documents",
    response_model=DocumentListResponseDTO,
)
def list_documents(
    project_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> DocumentListResponseDTO:
    """List all documents for a given project."""
    service = get_document_service(db)
    documents = service.list.execute(project_id, user.user_id)
    dto_documents = [DocumentResponseDTO.model_validate(d.__dict__) for d in documents]
    return DocumentListResponseDTO(documents=dto_documents)


# 🔹 Download document
@router.get(
    "/document/{document_id}",
    responses={200: {"content": {"application/octet-stream": {}}}},
)
def download_document(
    document_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> Response:
    """Download a document by ID."""
    service = get_document_service(db)
    file_bytes = service.download.execute(document_id, user.user_id)
    return Response(
        content=file_bytes.getvalue(), media_type="application/octet-stream"
    )


# 🔹 Update document
@router.put("/document/{document_id}", response_model=DocumentResponseDTO)
async def update_document(
    document_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
    file: UploadFile | None,
    filename: str = Form(...),
    description: str | None = Form(None),
    phase_id: int | None = Form(None),
    priority_id: int | None = Form(None),
) -> DocumentResponseDTO:
    """Replace document file and update metadata."""
    if file is None:
        raise HTTPException(status_code=400, detail="No file provided")
    service = get_document_service(db)
    file_bytes = BytesIO(await file.read())
    if file is None:
        file = File(...)
    updates = {
        "filename": filename,
        "description": description,
        "phase_id": phase_id,
        "priority_id": priority_id,
    }

    updated = service.update.execute(
        document_id=document_id,
        updates=updates,
        file_bytes=file_bytes,
        editor_id=user.user_id,
    )

    db.commit()
    return DocumentResponseDTO.model_validate(updated.__dict__)


# 🔹 Delete document
@router.delete("/document/{document_id}", response_model=DocumentResponseDTO)
def delete_document(
    document_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> DocumentResponseDTO:
    """Delete a document by ID."""
    service = get_document_service(db)
    deleted = service.delete.execute(document_id, user.user_id)
    db.commit()
    return DocumentResponseDTO.model_validate(deleted.__dict__)
