import asyncio
import logging
import os

from dotenv import load_dotenv
from whatsapp import WhatsApp

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
# Load environment variables from .env file
load_dotenv()

GRAPH_API_TOKEN = os.getenv("GRAPH_API_TOKEN")

app = WhatsApp(
    GRAPH_API_TOKEN,
    phone_number_id={
        os.environ["WA_DISPLAY_PHONE_NUMBER"]: os.environ["WA_PHONE_NUMBER_ID"]
    },
    logger=True,
    update_check=True,
    debug=True,
    # version="v18.0",
)


async def main():
    msg = app.create_message(
        to=os.environ["WA_TEST_RECIPIENT"], content="Hello world"
    )  # the create message function is not awaited as it doesn't call any API

    # we send the message and the call is saved for later as .send() doesn't wait for the request to be finished.
    msg = await msg.send()

    # Arbitrary 5 second sleep time so we are sure the request is closed - a while cycle can also be used.
    await asyncio.sleep(5)

    # check if the message request is closed and print the result in the terminal
    if msg.done():
        print(f"Result: {msg.result()}")
