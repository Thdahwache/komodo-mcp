"""Main entry point for Komodo MCP server."""

from komodo_mcp.server import server


def main() -> None:
    """Main entry point for the MCP server.
    
    Configuration will be provided either:
    1. Via client initialization options (preferred)
    2. Via environment variables (fallback)
    
    The server will validate configuration during initialization.
    """
    # Run the FastMCP server
    # FastMCP automatically handles stdio transport for MCP protocol
    # Configuration is handled during server initialization
    server.run()


if __name__ == "__main__":
    main()
