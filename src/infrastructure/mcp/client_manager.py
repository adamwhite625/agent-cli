"""
Manages the lifecycle and tool loading for MCP clients.
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Dict, List, Optional

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from src.infrastructure.config import config
from src.infrastructure.logger import app_logger
from src.infrastructure.mcp.bridge import McpToolWrapper
from src.tools.base import BaseTool


class McpClientManager:
    """
    Manages connections to multiple MCP servers defined in mcp_config.json.
    """

    def __init__(self, config_path: str = "configs/mcp_config.json"):
        self.config_path = Path(config_path)
        # Keeps references to context managers and sessions to keep connections alive
        self._exit_stacks = {}
        self._sessions: Dict[str, ClientSession] = {}
        self._tools: List[BaseTool] = []

    def _load_config(self) -> dict:
        if not self.config_path.exists():
            app_logger.warning(f"MCP config not found at {self.config_path}")
            return {}
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            app_logger.error(f"Failed to load MCP config: {e}")
            return {}

    def _inject_env_vars(self, env_config: dict) -> dict:
        """Merges configured env vars with real env vars from the AppSettings."""
        result_env = os.environ.copy()
        
        # Inject from AppSettings if present
        for key in env_config:
            if hasattr(config, key) and getattr(config, key):
                result_env[key] = getattr(config, key)
            elif key in os.environ:
                result_env[key] = os.environ[key]
            else:
                app_logger.warning(f"MCP Env var {key} is missing from config and environment.")
        return result_env

    async def initialize_all(self):
        """Starts all MCP servers defined in the config and fetches their tools."""
        mcp_config = self._load_config()
        servers = mcp_config.get("mcpServers", {})
        
        if not servers:
            return

        for server_name, server_info in servers.items():
            await self._connect_to_server(server_name, server_info)

    async def _connect_to_server(self, name: str, info: dict):
        command = info.get("command")
        args = info.get("args", [])
        env = info.get("env", {})
        
        if not command:
            app_logger.error(f"MCP server {name} is missing 'command'.")
            return

        server_env = self._inject_env_vars(env)
        
        server_params = StdioServerParameters(
            command=command,
            args=args,
            env=server_env
        )

        try:
            app_logger.info(f"Connecting to MCP server: {name}...")
            
            # Use AsyncExitStack-like approach or just direct context managers
            # We must hold the stdio_client context open
            from contextlib import AsyncExitStack
            stack = AsyncExitStack()
            
            read, write = await stack.enter_async_context(stdio_client(server_params))
            session = await stack.enter_async_context(ClientSession(read, write))
            
            await session.initialize()
            
            self._exit_stacks[name] = stack
            self._sessions[name] = session
            
            # Fetch tools immediately
            tools_response = await session.list_tools()
            for mcp_tool in tools_response.tools:
                self._tools.append(McpToolWrapper(session, mcp_tool, server_name=name))
                
            app_logger.info(f"MCP server '{name}' connected. Loaded {len(tools_response.tools)} tools.")
        except Exception as e:
            app_logger.error(f"Failed to connect to MCP server '{name}': {e}")

    def get_all_tools(self) -> List[BaseTool]:
        """Returns all tools fetched from all connected MCP servers."""
        return self._tools

    async def cleanup(self):
        """Closes all connections gracefully."""
        for name, stack in self._exit_stacks.items():
            try:
                await stack.aclose()
                app_logger.info(f"Closed MCP server '{name}'.")
            except Exception as e:
                app_logger.error(f"Error closing MCP server '{name}': {e}")
        
        self._exit_stacks.clear()
        self._sessions.clear()
        self._tools.clear()
