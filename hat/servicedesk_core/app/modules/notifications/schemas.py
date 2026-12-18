from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict

NotificationChannel = Literal["email", "console"]

class NotificationResponse(BaseModel):
    id: int
    recipient_id: int
    message: str
    channel: NotificationChannel
    sent_at: datetime

    model_config = ConfigDict(from_attributes=True)
