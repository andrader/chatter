import os

import httpx
from dotenv import load_dotenv
from rich import print

load_dotenv()
GRAPH_API_TOKEN = os.getenv("GRAPH_API_TOKEN")


MESSAGES_URL = "https://graph.facebook.com/v18.0/{business_phone_number_id}/messages"
HEADERS = {
    "Authorization": f"Bearer {GRAPH_API_TOKEN}",
}

phone_id = os.environ["WA_PHONE_NUMBER_ID"]
account_id = os.environ["WA_BUSINESS_ACCOUNT_ID"]
display_phone_number = os.environ["WA_DISPLAY_PHONE_NUMBER"]
test_recipient = os.environ["WA_TEST_RECIPIENT"]

HOST = "https://graph.facebook.com/v22.0"


def send_reply(text, to, message_id, business_phone_number_id):
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "text": {"body": text},
        "context": {"message_id": message_id},
    }
    url = MESSAGES_URL.format(
        business_phone_number_id=business_phone_number_id
    )  # Replace with your actual phone number ID

    with httpx.Client() as client:
        try:
            res = client.post(url, headers=HEADERS, json=payload)
            print(f"Response status code: {res.status_code}")
            print(f"Response content: {res.text}")
            res.raise_for_status()  # Raise an error for bad responses
        except httpx.HTTPStatusError as e:
            print(f"Error sending message: {e}\nResponse: {e.response.text}")


payload = {
    "object": "whatsapp_business_account",
    "entry": [
        {
            "id": account_id,
            "changes": [
                {
                    "value": {
                        "messaging_product": "whatsapp",
                        "metadata": {
                            "display_phone_number": display_phone_number,
                            "phone_number_id": phone_id,
                        },
                        "contacts": [
                            {"profile": {"name": "Test User"}, "wa_id": test_recipient}
                        ],
                        "messages": [
                            {
                                "from": test_recipient,
                                "id": "wamid.EXAMPLE",
                                "timestamp": "1746308474",
                                "text": {"body": "hello"},
                                "type": "text",
                            }
                        ],
                    },
                    "field": "messages",
                }
            ],
        }
    ],
}

message = (
    payload.get("entry", [{}])[0]
    .get("changes", [{}])[0]
    .get("value", {})
    .get("messages", [{}])[0]
)
business_phone_number_id = (
    payload.get("entry", [{}])[0]
    .get("changes", [{}])[0]
    .get("value", {})
    .get("metadata", {})
    .get("phone_number_id")
)


def get_phone_numbers(account_id):
    url = f"{HOST}/{account_id}/phone_numbers"
    params = {"access_token": GRAPH_API_TOKEN}
    with httpx.Client() as client:
        try:
            res = client.get(url, params=params)
            print(f"Response status code: {res.status_code}")
            print(f"Response content:\n{res.text}")
            res.raise_for_status()  # Raise an error for bad responses
        except httpx.HTTPStatusError as e:
            print(f"Error sending message: {e}\nResponse: {e.response.text}")


get_phone_numbers(account_id)

# send_reply(
#     text="Hello world",
#     to=message.get("from"),
#     message_id=message.get("id"),
#     business_phone_number_id=phone_id,
# )
