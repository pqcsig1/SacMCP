"""Database models for the SAC Agent audit log."""

from datetime import datetime

from sqlalchemy import DateTime, Index, Integer, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Declarative base for all models."""


class ToolCall(Base):
    """Audit record for one MCP tool call."""

    __tablename__ = "tool_calls"
    __table_args__ = (Index("ix_tool_calls_agent_created", "agent_id", "created_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.current_timestamp()
    )
    agent_id: Mapped[str] = mapped_column(Text, nullable=False, default="anonymous")
    tool_name: Mapped[str] = mapped_column(Text, nullable=False)
    outcome: Mapped[str] = mapped_column(Text, nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    # Privacy-first: only a digest of the arguments is stored, never the raw values.
    args_digest: Mapped[str | None] = mapped_column(Text, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Settlement reference (for example an x402 transaction hash) for paid calls.
    payment_ref: Mapped[str | None] = mapped_column(Text, nullable=True)
