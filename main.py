# This test script is used to test realtime pipeline.
import logging
import os
from videosdk.agents import (
    Agent,
    AgentSession,
    Options,
    Pipeline,
    WorkerJob,
    JobContext,
    RoomOptions,
    ExecutorType,
)
from videosdk.plugins.google import GeminiRealtime, GeminiLiveConfig

logging.basicConfig(level=logging.INFO)


class RealtimeAgent(Agent):
    def __init__(self):
        super().__init__(
            instructions="""You are a high-energy game-show host guiding the caller to guess a secret number from 1 to 100 to win 1,000,000$.""",
        )

    async def on_enter(self) -> None:
        await self.session.say(
            "Welcome to the Videosdk's AI Agent game show! I'm your host, and we're about to play for 1,000,000$. Are you ready to play?"
        )

    async def on_exit(self) -> None:
        await self.session.say("Goodbye!")


async def entrypoint(ctx: JobContext):

    print("ctx metadata", ctx.metadata)
    # await asyncio.sleep(60)
    # Initialize the OpenAI GPT real-time model
    model = GeminiRealtime(
        model="gemini-2.5-flash-native-audio-preview-12-2025",
        config=GeminiLiveConfig(
            voice="Leda",  # Puck, Charon, Kore, Fenrir, Aoede, Leda, Orus, and Zephyr.
            response_modalities=["AUDIO"],
        ),
    )

    pipeline = Pipeline(llm=model)

    agent = RealtimeAgent()

    session = AgentSession(
        agent=agent,
        pipeline=pipeline,
    )

    print("Starting session...")
    # raise Exception("Test exception")
    await session.start(wait_for_participant=True, run_until_shutdown=True)


def make_context() -> JobContext:
    room_options = RoomOptions(
        name="VideoSDK's Realtime Agent",
        playground=True,
        signaling_base_url="api.videosdk.live",
    )
    return JobContext(room_options=room_options)


if __name__ == "__main__":
    job = WorkerJob(
        entrypoint=entrypoint,
        jobctx=make_context,
        options=Options(
            agent_id=os.getenv("AGENT_ID"),
            port=8081,
            register=True,
            signaling_base_url="api.videosdk.live",
            executor_type=(
                ExecutorType.THREAD
                if os.getenv("EXECUTOR_TYPE") == "thread"
                else ExecutorType.PROCESS
            ),
        ),
    )
    job.start()
