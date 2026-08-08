from sqlalchemy import ForeignKey, ForeignKeyConstraint, UniqueConstraint, inspect
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from core import conf


class Base(AsyncAttrs, DeclarativeBase):
    pass
