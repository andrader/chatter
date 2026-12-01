import asyncio
import logging
from typing import Any, Dict, List, Optional

from fastmcp import FastMCP
from pydantic import BaseModel

# Import the WhatsApp client from the existing implementation
from src.zap.wa_api import app as whatsapp_client

# Set up logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("whatsapp_mcp")

# Create the FastMCP server
mcp = FastMCP(
    name="WhatsApp MCP Server",
    description="A FastMCP server for WhatsApp API integration",
    instructions="Use this server to send WhatsApp messages and process webhooks.",
)


# Define data models
class MessageContent(BaseModel):
    """Content of a WhatsApp message"""

    body: str


class WhatsAppMessage(BaseModel):
    """Structure of a WhatsApp message"""

    to: str
    content: str


class WebhookPayload(BaseModel):
    """Structure of a WhatsApp webhook payload"""

    object: str
    entry: List[Dict[str, Any]]


class MessageInfo(BaseModel):
    """Information extracted from a message"""

    from_number: str
    message_id: str
    timestamp: str
    text: str
    sender_name: Optional[str] = None


# Define tools


@mcp.tool()
async def send_message(message: WhatsAppMessage) -> dict:
    """
    Send a message to a WhatsApp number.

    Args:
        message: The message to send, including recipient number and content

    Returns:
        Dictionary with the result of the operation
    """
    try:
        msg = whatsapp_client.create_message(to=message.to, content=message.content)

        # Send the message
        msg = await msg.send()

        # Wait for the message to be processed
        await asyncio.sleep(2)

        if msg.done():
            result = msg.result()
            return {
                "status": "success",
                "message_id": result.get("messages", [{}])[0].get("id", "unknown"),
                "result": result,
            }
        else:
            return {
                "status": "pending",
                "message": "Message was sent but result is not yet available",
            }
    except Exception as e:
        logger.error(f"Error sending message: {str(e)}")
        return {"status": "error", "error": str(e)}


@mcp.tool()
async def reply_to_message(message_id: str, content: str) -> dict:
    """
    Reply to a specific WhatsApp message by its ID.

    Args:
        message_id: The ID of the message to reply to
        content: The content of the reply

    Returns:
        Dictionary with the result of the operation
    """
    try:
        # Create a message object using the message ID
        msg = whatsapp_client.create_message(message_id=message_id)

        # Reply to the message
        reply_msg = msg.reply(content)

        # Send the reply
        result = await reply_msg.send()

        # Wait for the message to be processed
        await asyncio.sleep(2)

        if result.done():
            return {"status": "success", "result": result.result()}
        else:
            return {
                "status": "pending",
                "message": "Reply was sent but result is not yet available",
            }
    except Exception as e:
        logger.error(f"Error replying to message: {str(e)}")
        return {"status": "error", "error": str(e)}


@mcp.tool()
def extract_message_info(payload: WebhookPayload) -> MessageInfo:
    """
    Extract message information from a webhook payload.

    Args:
        payload: The webhook payload received from WhatsApp

    Returns:
        Structured information about the message
    """
    try:
        # Extract the message from the payload
        message = (
            payload.entry[0]
            .get("changes", [{}])[0]
            .get("value", {})
            .get("messages", [{}])[0]
        )

        # Extract sender info
        contact = (
            payload.entry[0]
            .get("changes", [{}])[0]
            .get("value", {})
            .get("contacts", [{}])[0]
        )

        sender_name = contact.get("profile", {}).get("name", None)

        # Extract message details
        from_number = message.get("from", "")
        message_id = message.get("id", "")
        timestamp = message.get("timestamp", "")
        text = message.get("text", {}).get("body", "")

        return MessageInfo(
            from_number=from_number,
            message_id=message_id,
            timestamp=timestamp,
            text=text,
            sender_name=sender_name,
        )
    except Exception as e:
        logger.error(f"Error extracting message info: {str(e)}")
        raise ValueError(f"Failed to extract message info: {str(e)}")


@mcp.tool()
async def process_webhook(payload: WebhookPayload) -> dict:
    """
    Process an incoming webhook from WhatsApp.

    Args:
        payload: The webhook payload received from WhatsApp

    Returns:
        Dictionary with processing result
    """
    try:
        # Use the WhatsApp client to process the webhook
        msg = whatsapp_client.create_message(data=payload.dict())

        # Extract message info
        message_info = extract_message_info(payload)

        return {
            "status": "success",
            "message_extracted": True,
            "message_info": message_info.dict(),
        }
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        return {"status": "error", "error": str(e)}


# Run the server if the script is executed directly
if __name__ == "__main__":
    try:
        print(f"Starting {mcp.name}...")
        mcp.run()
    except KeyboardInterrupt:
        print("Server stopped")
