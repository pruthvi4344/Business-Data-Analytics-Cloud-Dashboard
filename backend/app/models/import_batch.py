import uuid

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import ImportFormat, ImportStatus
from app.models.mixins import TimestampMixin, UUIDPKMixin


class ImportBatch(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "import_batches"

    source_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    checksum: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    source: Mapped[str] = mapped_column(String(50), nullable=False, default="upload")
    format: Mapped[ImportFormat] = mapped_column(
        Enum(ImportFormat, name="import_format", native_enum=False), nullable=False
    )
    uploaded_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    status: Mapped[ImportStatus] = mapped_column(
        Enum(ImportStatus, name="import_status", native_enum=False),
        nullable=False,
        default=ImportStatus.PENDING,
    )
    row_count: Mapped[int | None] = mapped_column(Integer)
