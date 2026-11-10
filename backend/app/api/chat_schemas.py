from pydantic import BaseModel, Field

class ChatMessageRequest(BaseModel):
    consultant_id: int = Field(gt=0)
    conversation_id: int | None = Field(default=None, gt=0)
    message: str = Field(min_length=1, max_length=12000)
    language: str = Field(default="hi", min_length=2, max_length=12)

class ChatMessageResponse(BaseModel):
    conversation_id: int
    user_message_id: int
    assistant_message_id: int
    reply: str
    credits_charged: int
    paid_credits: int
    bonus_credits: int
    total_credits: int
