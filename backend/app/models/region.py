from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin, UUIDPKMixin

if TYPE_CHECKING:
    from app.models.customer import Customer


class Region(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "regions"

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    customers: Mapped[list["Customer"]] = relationship(back_populates="region")
