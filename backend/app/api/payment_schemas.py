from pydantic import BaseModel, Field

class CreateOrderRequest(BaseModel):
    plan_id: int = Field(gt=0)
    offer_id: int | None = Field(default=None, gt=0)

class CreateOrderResponse(BaseModel):
    order_id: str
    amount_paise: int
    currency: str
    key_id: str

class VerifyPaymentRequest(BaseModel):
    razorpay_order_id: str = Field(min_length=5, max_length=100)
    razorpay_payment_id: str = Field(min_length=5, max_length=100)
    razorpay_signature: str = Field(min_length=20, max_length=200)
