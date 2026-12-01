import logging
import os

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, Runner
from dotenv import load_dotenv
from rich import print
from whatsapp import AsyncWhatsApp

from chatter.agents.utils import process_events
from zap.models import (
    AudioMessage,
    DocumentMessage,
    ImageMessage,
    TextMessage,
    VideoMessage,
    WebhookPayload,
)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

load_dotenv()
GRAPH_API_TOKEN = os.environ["FB_API_TOKEN"]
MESSAGES_URL = "https://graph.facebook.com/v18.0/{business_phone_number_id}/messages"
HEADERS = {
    "Authorization": f"Bearer {GRAPH_API_TOKEN}",
}


async def handle_webhook(webhook_payload: WebhookPayload):
    for entry in webhook_payload.entry:
        print(f"Entry: {entry.id}")
        for change in entry.changes:
            print(f"Change: {change.field}")
            value = change.value

            business_phone_number_id = value.metadata.phone_number_id
            print(f"Business phone number ID: {business_phone_number_id}")
            print(f"Metadata: {value.metadata}")
            print(f"Contacts: {value.contacts}")
            if value.messages:
                for message in value.messages:
                    await handle_message(message, business_phone_number_id)


class Bot:
    def __init__(self):
        self.wpp = AsyncWhatsApp(
            GRAPH_API_TOKEN,
            phone_number_id={
                os.environ["WA_DISPLAY_PHONE_NUMBER"]: os.environ["WA_PHONE_NUMBER_ID"]
            },
            logger=True,
            update_check=True,
            debug=True,
            # version="v18.0",
        )

        self.client = AsyncOpenAI(
            api_key=os.getenv("ALIBABA_CLOUD_API_KEY"),
            base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
        )
        self.agent = Agent(
            name="Assistant",
            model=OpenAIChatCompletionsModel(
                model="qwen-turbo-latest",
                openai_client=self.client,
            ),
            instructions="You are a helpful assistant. You are given a message from a user. You need to reply to the user in a friendly and helpful way.",
            tools=[],
        )

    async def run(self, message: TextMessage, business_phone_number_id):
        await self.agent_reply(message, business_phone_number_id)

    async def agent_reply(self, message: TextMessage, business_phone_number_id):
        prompt = f"{message.text.body}"

        events = Runner.run_streamed(self.agent, input=prompt).stream_events()

        events = process_events(events)

        async for event in events:
            content = event.get("content")
            if content:
                msg = self.wpp.create_message(
                    to=message.from_, content=content
                )  # the create message function is not awaited as it doesn't call any API

                # we send the message and the call is saved for later as .send() doesn't wait for the request to be finished.
                msg = await msg.send()

                # msg is a future, so we need to await it
                await msg


agent_reply = Bot()


async def handle_message(message, business_phone_number_id):
    if isinstance(message, TextMessage):
        print("Text:", message.text.body)
        await agent_reply.run(message, business_phone_number_id)

    elif isinstance(message, ImageMessage):
        print("Image ID:", message.image.id)
    elif isinstance(message, AudioMessage):
        print("Audio ID:", message.audio.id)
    elif isinstance(message, DocumentMessage):
        print("Document filename:", message.document.filename)
    elif isinstance(message, VideoMessage):
        print("Video ID:", message.video.id)
    else:
        print("Unknown message type:", message.type)
