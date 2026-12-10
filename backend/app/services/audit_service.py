from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid
from datetime import datetime

from app.models.audit import AuditLog, AuditAction, SystemLog, Notification
from app.models.user import User


class AuditService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def log(
        self,
        user_id: Optional[uuid.UUID],
        action: AuditAction,
        entity_type: str,
        entity_id: Optional[uuid.UUID] = None,
        entity_display: Optional[str] = None,
        old_values: Optional[Dict[str, Any]] = None,
        new_values: Optional[Dict[str, Any]] = None,
        changed_fields: Optional[List[str]] = None,
        description_fr: Optional[str] = None,
        description_ar: Optional[str] = None,
        description_en: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        session_id: Optional[str] = None,
        query_params: Optional[Dict[str, Any]] = None,
    ) -> AuditLog:
        log = AuditLog(
            user_id=user_id,
            session_id=session_id,
            ip_address=ip_address,
            user_agent=user_agent,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            entity_display=entity_display,
            old_values=old_values,
            new_values=new_values,
            changed_fields=changed_fields,
            description_fr=description_fr,
            description_ar=description_ar,
            description_en=description_en,
            metadata=metadata,
            query_params=query_params,
        )
        self.db.add(log)
        await self.db.flush()
        return log

    async def log_system(
        self,
        level: str,
        logger: str,
        message: str,
        module: Optional[str] = None,
        function: Optional[str] = None,
        line_number: Optional[int] = None,
        traceback: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        user_id: Optional[uuid.UUID] = None,
        request_id: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> SystemLog:
        log = SystemLog(
            level=level,
            logger=logger,
            message=message,
            module=module,
            function=function,
            line_number=line_number,
            traceback=traceback,
            context=context,
            user_id=user_id,
            request_id=request_id,
            ip_address=ip_address,
        )
        self.db.add(log)
        await self.db.flush()
        return log

    async def create_notification(
        self,
        user_id: uuid.UUID,
        type: str,
        title_fr: str,
        title_ar: str,
        title_en: str,
        message_fr: Optional[str] = None,
        message_ar: Optional[str] = None,
        message_en: Optional[str] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[uuid.UUID] = None,
        action_url: Optional[str] = None,
        priority: int = 0,
        expires_at: Optional[datetime] = None,
    ) -> Notification:
        notification = Notification(
            user_id=user_id,
            type=type,
            title_fr=title_fr,
            title_ar=title_ar,
            title_en=title_en,
            message_fr=message_fr,
            message_ar=message_ar,
            message_en=message_en,
            entity_type=entity_type,
            entity_id=entity_id,
            action_url=action_url,
            priority=priority,
            expires_at=expires_at,
        )
        self.db.add(notification)
        await self.db.flush()
        return notification

    async def notify_admins(
        self,
        type: str,
        title_fr: str,
        title_ar: str,
        title_en: str,
        message_fr: Optional[str] = None,
        message_ar: Optional[str] = None,
        message_en: Optional[str] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[uuid.UUID] = None,
        action_url: Optional[str] = None,
        priority: int = 1,
    ) -> List[Notification]:
        result = await self.db.execute(
            select(User).where(
                User.role.in_(["super_admin", "admin"]),
                User.status == "active",
                User.is_deleted == False
            )
        )
        admins = result.scalars().all()

        notifications = []
        for admin in admins:
            notif = await self.create_notification(
                user_id=admin.id,
                type=type,
                title_fr=title_fr,
                title_ar=title_ar,
                title_en=title_en,
                message_fr=message_fr,
                message_ar=message_ar,
                message_en=message_en,
                entity_type=entity_type,
                entity_id=entity_id,
                action_url=action_url,
                priority=priority,
            )
            notifications.append(notif)

        return notifications

    async def get_user_notifications(
        self,
        user_id: uuid.UUID,
        unread_only: bool = False,
        limit: int = 50,
    ) -> List[Notification]:
        query = select(Notification).where(Notification.user_id == user_id)

        if unread_only:
            query = query.where(Notification.is_read == False)

        query = query.order_by(Notification.created_at.desc()).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def mark_as_read(self, notification_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(Notification).where(
                Notification.id == notification_id,
                Notification.user_id == user_id
            )
        )
        notification = result.scalar_one_or_none()

        if not notification:
            return False

        notification.is_read = True
        notification.read_at = datetime.now()
        await self.db.commit()
        return True

    async def mark_all_as_read(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(Notification).where(
                Notification.user_id == user_id,
                Notification.is_read == False
            )
        )
        notifications = result.scalars().all()

        for notif in notifications:
            notif.is_read = True
            notif.read_at = datetime.now()

        await self.db.commit()
        return len(notifications)