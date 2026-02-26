from fastapi import APIRouter

router = APIRouter()

@router.post("/create")
def create_payment():
    pass

@router.post("/webhook")
def payment_webhook():
    pass
