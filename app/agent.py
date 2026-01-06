from app.mcp_server import MCPServer


class Agent:
    """
    Agent = thin wrapper over MCPServer.
    Responsible for exposing chat interfaces,
    NOT for business logic.
    """

    def __init__(self):
        self.mcp = MCPServer()

    # -----------------------------
    # Non-streaming chat (API style)
    # -----------------------------
    def chat(self, user_input: str) -> str:
        return self.mcp.handle_query(user_input)

    # -----------------------------
    # Streaming chat (CLI / UI)
    # -----------------------------
    def chat_stream(self, user_input: str):
        """
        Generator that yields tokens for streaming output
        """
        return self.mcp.handle_query_stream(user_input)
