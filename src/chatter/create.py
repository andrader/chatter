# client = OpenAI()


from chatter.agents import client


def create(messages, response_model, model="gpt-4o-mini", temperature=0, **kwargs):
    """Create a response from the assistant."""
    response = client.chat.completions.create(
        response_model=response_model,
        messages=messages,
        model=model,
        temperature=temperature,
    )
    return response
