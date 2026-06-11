"""
Tool registry — imports and registers all tool modules with the MCP server.
Add new tool modules here as you build them.
"""

from friday.tools import web, system, utils
from .desktop_tools import register as register_desktop_tools
from .memory_tools import register as register_memory_tools
from .screen_tools import register as register_screen_tools


def register_all_tools(mcp):
    """Register all tool groups onto the MCP server instance."""
    web.register(mcp)
    register_desktop_tools(mcp)
    register_memory_tools(mcp)
    register_screen_tools(mcp)
    system.register(mcp)
    utils.register(mcp)
 