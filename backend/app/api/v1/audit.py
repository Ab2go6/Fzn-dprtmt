from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload
from uuid import UUID
from datetime import datetime

from app.core.database import get_db
from app.api.deps import get_current_user, require_permission
from app.models.user import User
from app.models.audit import AuditLog, AuditAction
from app.schemas.common import PaginatedResponse

router = APIRouter(tags=["Audit Logs"])


@router.get("", response_model=PaginatedResponse)
async def list_audit_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    user_id: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    entity_type: Optional[str] = Query(None),
    entity_id: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("audit:read")),
):
    """List audit logs with filters"""
    query = select(AuditLog).options(selectinload(AuditLog.user))

    if user_id:
        query = query.where(AuditLog.user_id == UUID(user_id))
    if action:
        try:
            query = query.where(AuditLog.action == AuditAction(action))
        except ValueError:
            pass  # Invalid action, ignore filter
    if entity_type:
        query = query.where(AuditLog.entity_type == entity_type)
    if entity_id:
        query = query.where(AuditLog.entity_id == UUID(entity_id))
    if date_from:
        try:
            dt = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
            query = query.where(AuditLog.created_at >= dt)
        except ValueError:
            pass
    if date_to:
        try:
            dt = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
            query = query.where(AuditLog.created_at <= dt)
        except ValueError:
            pass

    # Sorting
    sort_column = getattr(AuditLog, sort_by, AuditLog.created_at)
    if sort_order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    logs = result.scalars().all()

    items = []
    for log in logs:
        user_name = log.user.full_name if log.user else "System"
        items.append({
            "id": str(log.id),
            "user_id": str(log.user_id) if log.user_id else None,
            "user_name": user_name,
            "session_id": log.session_id,
            "ip_address": log.ip_address,
            "action": log.action.value,
            "entity_type": log.entity_type,
            "entity_id": str(log.entity_id) if log.entity_id else None,
            "entity_display": log.entity_display,
            "old_values": log.old_values,
            "new_values": log.new_values,
            "changed_fields": log.changed_fields,
            "description_fr": log.description_fr,
            "description_ar": log.description_ar,
            "description_en": log.description_en,
            "extra_metadata": log.extra_metadata,
            "query_params": log.query_params,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        })

    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
        has_next=page * page_size < total,
        has_prev=page > 1,
    )


@router.get("/actions")
async def get_audit_actions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("audit:read")),
):
    """Get list of available audit actions"""
    return [action.value for action in AuditAction]


@router.get("/entity-types")
async def get_audit_entity_types(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permission("audit:read")),
):
    """Get list of entity types that have audit logs"""
    result = await db.execute(
        select(AuditLog.entity_type).distinct().where(AuditLog.entity_type.is_not(None))
    )
    return [row[0] for row in result.all()]