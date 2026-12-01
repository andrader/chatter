import streamlit as st
import streamlit_mermaid as stm

from chatter.agents import agent_runner
from chatter.utils import generate_title, save_conversation

state = st.session_state


def init_var(key, value: None):
    """Initialize a variable in the session state."""
    if key not in state:
        state[key] = value


# Set page configuration
st.set_page_config(page_title="Streamlit Chat Interface", page_icon="💬")
st.title("Chatter")

# Initialize state variables
init_var("messages", [])
init_var("conversation_title", None)

messages: list = state["messages"]


# Sidebar for conversation management
with st.sidebar:
    st.header("Conversations")
    if state.conversation_title:
        st.write(f"{state.conversation_title}")


# Display chat messages from history
def add_message(message):
    messages.append(message)

    if message["role"] == "system":
        return

    with st.chat_message(message["role"]):
        content = message["content"]

        if "metadata" in message:
            metadata = message["metadata"]
            if metadata["type"] == "mermaid":
                stm.st_mermaid(metadata["data"])
        else:
            st.markdown(content, unsafe_allow_html=True)


def render_all_chat_messages(messages):
    """Render all chat messages in the chat container."""
    for message in messages:
        add_message(message)


def main():
    render_all_chat_messages(messages)

    prompt = st.chat_input("What's on your mind?")

    if prompt:
        user_message = {"role": "user", "content": prompt}
        add_message(user_message)

        messages_generator = agent_runner(messages)
        for response_message in messages_generator:
            add_message(response_message)

        if not state.conversation_title:
            state.conversation_title = generate_title(messages)

        if state.conversation_title:
            save_conversation(messages, state.conversation_title)
