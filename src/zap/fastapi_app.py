import os

from agents import set_tracing_disabled
from dotenv import load_dotenv
from fastapi import (
    BackgroundTasks,
    FastAPI,
    HTTPException,
    Query,
    Request,
    Response,
    status,
)
from rich import print

from zap.logic import handle_webhook
from zap.models import WebhookPayload

set_tracing_disabled(True)
load_dotenv()

APPLICATION_PORT = 5678
WEBHOOK_VERIFY_TOKEN = os.getenv("WEBHOOK_VERIFY_TOKEN")


app = FastAPI()


@app.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    if hub_mode == "subscribe" and hub_verify_token == WEBHOOK_VERIFY_TOKEN:
        print("Webhook verified successfully!")
        return Response(content=hub_challenge)
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)


@app.post("/webhook")
async def whatsapp_webhook(request: Request, background_tasks: BackgroundTasks):
    print("Received WhatsApp webhook:")

    payload = await request.json()

    payload = WebhookPayload(**payload)

    print(payload.model_dump_json(indent=2))

    background_tasks.add_task(handle_webhook, payload)

    return {"status": "success", "message": "WhatsApp webhook processed"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "zap.fastapi_app:app", host="127.0.0.1", port=APPLICATION_PORT, reload=True
    )
