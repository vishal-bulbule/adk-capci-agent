import os

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StreamableHTTPConnectionParams,
)


load_dotenv()

CAPCI_API_KEY = os.getenv("CAPCI_API_KEY")
CAPCI_MCP_URL = os.getenv(
    "CAPCI_MCP_URL",
    "https://mcp.capci.app/mcp",
)

if not CAPCI_API_KEY:
    raise RuntimeError(
        "CAPCI_API_KEY is missing from the .env file."
    )

if CAPCI_API_KEY.startswith("capci_REPLACE"):
    raise RuntimeError(
        "Replace the CAPCI_API_KEY placeholder with your actual CapCI key."
    )


capci_toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=CAPCI_MCP_URL,
        headers={
            "x-api-key": CAPCI_API_KEY,
            # Downscaled inline image + full-res URL. Without this, the server
            # returns full-res base64 which Gemini re-ingests as text and blows
            # past its token limit (400 INVALID_ARGUMENT). Required for ADK/Gemini.
            "x-capci-inline": "preview",
            "Accept": "application/json, text/event-stream",
            "Content-Type": "application/json",
        },
    ),
)


root_agent = Agent(
    name="capci_agent",
    model="gemini-2.5-flash",
    description=(
        "A simple ADK agent connected to the CapCI MCP server."
    ),
    instruction="""
You are a CapCI assistant.

Use the available CapCI MCP tools whenever the user asks you to
create or edit visual content such as posts, diagrams, carousels,
charts, animations, or branded assets.

For this test:
1. Always use an MCP tool when the user explicitly asks you to test CapCI.
2. Do not claim that content was created unless the MCP tool succeeds.
3. Report any authentication, validation, or MCP connection errors clearly.
4. Keep test requests simple.

When a tool returns an image, display it inline as a markdown image on its
own line, using the exact viewUrl from the tool result, then add a download
link below it:
    ![<title>](<viewUrl>)
    [Download](<downloadUrl>)
Use only the URLs the tool returned; never invent a URL.
""",
    tools=[capci_toolset],
)