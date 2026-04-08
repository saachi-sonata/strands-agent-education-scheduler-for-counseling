#!/usr/bin/env python3
"""AgentCore Runtime entrypoint for Education Scheduler for Counseling.

Uses the bedrock-agentcore SDK which automatically sets up:
  - POST /invocations
  - GET  /ping
  - Port 8080

Deploy:
    pip install bedrock-agentcore
    agentcore deploy
"""

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from agents.education_scheduler_for_counseling import create_education_scheduler_for_counseling_agent

app = BedrockAgentCoreApp()
agent = create_education_scheduler_for_counseling_agent()


@app.entrypoint
async def invoke(payload):
    """Handle agent invocations from AgentCore."""
    prompt = payload.get("prompt", "")
    result = agent(prompt)
    return {"result": str(result)}


if __name__ == "__main__":
    app.run()
