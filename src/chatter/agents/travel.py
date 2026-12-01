import asyncio

from agents import Agent, Runner

from chatter.llm import get_client

client = get_client()

dummy_agent_1 = Agent(
    name="Dummy Agent 1",
    instructions="You are Dummy Agent 1. Respond to all inputs with 'Response from Dummy Agent 1'.",
    model=client,
)

dummy_agent_2 = Agent(
    name="Dummy Agent 2",
    instructions="You are Dummy Agent 2. Respond to all inputs with 'Response from Dummy Agent 2'.",
    model=client,
)

router_agent = Agent(
    name="Router Agent",
    instructions="Route the input to the appropriate dummy agent based on the input content.",
    handoffs=[dummy_agent_1, dummy_agent_2],
)


async def main():
    input_1 = "This is for Dummy Agent 1"
    input_2 = "This is for Dummy Agent 2"

    result_1 = await Runner.run(router_agent, input_1)
    print(f"Input: {input_1}\nOutput: {result_1.final_output}\n")

    result_2 = await Runner.run(router_agent, input_2)
    print(f"Input: {input_2}\nOutput: {result_2.final_output}\n")


if __name__ == "__main__":
    asyncio.run(main())
