"""SQLAlchemy adapter for DocumentRepository."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.orm import Session

from core.domain.document_domain import Document
from core.ports.document_repo import DocumentRepository
from infra.db.models.documents import DocumentModel


class SqlAlchemyDocumentPort(DocumentRepository):
    """SQLAlchemy implementation of DocumentRepository."""

    def __init__(self, db: Session) -> None:
        """Initialize with a SQLAlchemy session."""
        self.db = db

    def save(self, document: Document) -> Document:
        """Persist a Document and return the updated domain object."""
        self._ensure_phase(document.phase_id)
        self._ensure_priority(document.priority_id)
        self._ensure_storage(document.storage_id)
        self._ensure_filetype(document.filetype_id)

        data = document.to_dict()
        data.pop("document_id", None)  # ✅ defensivo
        model = DocumentModel(**data)

        self.db.add(model)
        self.db.flush()
        self.db.refresh(model)

        document.document_id = model.document_id
        return document  # ✅ ahora retorna el objeto actualizado

    def get_by_id(self, document_id: int) -> Document | None:
        """Retrieve a document by its ID."""
        model = self.db.get(DocumentModel, document_id)
        return self._to_domain(model) if model else None

    def list_by_project(self, project_id: UUID) -> list[Document]:
        """List all documents linked to a project."""
        models = (
            self.db.query(DocumentModel)
            .filter(DocumentModel.project_id == project_id)
            .order_by(DocumentModel.uploaded_at.desc())
            .all()
        )
        return [self._to_domain(m) for m in models]

    def update(self, document: Document) -> Document:
        """Update document metadata and return updated domain object."""
        if document.document_id is None:
            raise ValueError("Cannot update document without document_id.")

        model = self.db.get(DocumentModel, document.document_id)
        if not model:
            raise ValueError("Document not found.")

        for key, value in document.to_dict().items():
            setattr(model, key, value)

        model.updated_at = datetime.now(UTC)
        self.db.flush()
        self.db.refresh(model)

        return self._to_domain(model)

    def delete(self, document_id: int, editor_id: int) -> None:
        """Soft-delete a document."""
        model = self.db.get(DocumentModel, document_id)
        if not model:
            raise ValueError("Document not found.")

        now = datetime.now(UTC)
        model.deleted_at = now
        model.updated_at = now
        model.updated_by = editor_id

        self.db.flush()
        self.db.refresh(model)

    def _ensure_phase(self, phase_id: int | None) -> None:
        """Ensure phase exists in reference table."""
        if not phase_id:
            return
        exists = self.db.execute(
            text("SELECT 1 FROM reference.phase_reference WHERE phase_id = :id"),
            {"id": phase_id},
        ).scalar()
        if not exists:
            self.db.execute(
                text(
                    "INSERT INTO reference.phase_reference \
                        (phase_id, phase_name) VALUES (:id, :name)"
                ),
                {"id": phase_id, "name": f"Phase {phase_id}"},
            )

    def _ensure_priority(self, priority_id: int | None) -> None:
        """Ensure priority exists in reference table."""
        if not priority_id:
            return
        exists = self.db.execute(
            text("SELECT 1 FROM reference.priority_reference WHERE priority_id = :id"),
            {"id": priority_id},
        ).scalar()
        if not exists:
            self.db.execute(
                text(
                    "INSERT INTO reference.priority_reference \
                        (priority_id, priority_name) VALUES (:id, :name)"
                ),
                {"id": priority_id, "name": f"Priority {priority_id}"},
            )

    def _ensure_storage(self, storage_id: int | None) -> None:
        """Ensure storage exists in reference table."""
        if not storage_id:
            return
        exists = self.db.execute(
            text("SELECT 1 FROM reference.storage_reference WHERE storage_id = :id"),
            {"id": storage_id},
        ).scalar()
        if not exists:
            self.db.execute(
                text(
                    "INSERT INTO reference.storage_reference \
                        (storage_id, storage_name) VALUES (:id, :name)"
                ),
                {"id": storage_id, "name": f"Storage {storage_id}"},
            )

    def _ensure_filetype(self, filetype_id: int | None) -> None:
        """Ensure filetype exists in reference table."""
        if not filetype_id:
            return
        exists = self.db.execute(
            text("SELECT 1 FROM reference.filetype_reference WHERE filetype_id = :id"),
            {"id": filetype_id},
        ).scalar()
        if not exists:
            self.db.execute(
                text(
                    "INSERT INTO reference.filetype_reference \
                        (filetype_id, filetype_name) VALUES (:id, :name)"
                ),
                {"id": filetype_id, "name": f"Filetype {filetype_id}"},
            )

    def _to_domain(self, model: DocumentModel) -> Document:
        """Convert ORM model to domain entity."""
        return Document(
            document_id=model.document_id,
            project_id=model.project_id,
            filename=model.filename,
            filetype_id=model.filetype_id,
            storage_id=model.storage_id,
            uploaded_by=model.uploaded_by,
            image_url=model.image_url,
            version=float(model.version),
            priority_id=model.priority_id,
            phase_id=model.phase_id,
            description=model.description,
            checksum=model.checksum,
            custom_properties=model.custom_properties,
            uploaded_at=model.uploaded_at,
            updated_at=model.updated_at,
            updated_by=model.updated_by,
            deleted_at=model.deleted_at,
        )
