"""Template MCP Server implementation.

This module contains the main Template MCP Server class that provides
tools for MCP clients. It uses FastMCP to register and manage MCP capabilities.
"""

from fastmcp import FastMCP

from template_mcp_server.src.settings import settings

# Import tools from the tools package
from template_mcp_server.src.tools.code_review_tool import (
    generate_code_review_prompt,
)
from template_mcp_server.src.tools.multiply_tool import (
    multiply_numbers,
)
from template_mcp_server.src.tools.redhat_logo_tool import (
    get_redhat_logo,
)
from template_mcp_server.src.tools.observability_tools import (
    get_metric_statistics_tool,
    get_system_health_tool,
    get_trace_tool,
    query_anomalies_tool,
    query_incidents_tool,
    query_logs_tool,
    query_metrics_tool,
    resolve_incident_tool,
    run_ai_analysis_tool,
)
from template_mcp_server.utils.pylogger import (
    force_reconfigure_all_loggers,
    get_python_logger,
)

logger = get_python_logger()


class TemplateMCPServer:
    """Main Template MCP Server implementation following tools-first architecture.

    This server provides only tools, not resources or prompts, adhering to
    the tools-first architectural pattern for MCP servers.
    """

    def __init__(self):
        """Initialize the MCP server with template tools following tools-first architecture."""
        try:
            # Initialize FastMCP server
            self.mcp = FastMCP("template")

            # Force reconfigure all loggers after FastMCP initialization to ensure structured logging
            force_reconfigure_all_loggers(settings.PYTHON_LOG_LEVEL)

            self._register_mcp_tools()

            logger.info("Template MCP Server initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Template MCP Server: {e}")
            raise

    def _register_mcp_tools(self) -> None:
        """Register MCP tools for template operations (tools-first architecture).

        Registers all available tools with the FastMCP server instance.
        In tools-first architecture, the server only provides tools.
        Currently includes:
        - multiply_numbers: Basic arithmetic operations
        - generate_code_review_prompt: Code review prompt generation
        - get_redhat_logo: Red Hat logo retrieval as base64
        - Observability tools: AI-powered infrastructure monitoring
        """
        # Register template tools
        self.mcp.tool()(multiply_numbers)
        self.mcp.tool()(generate_code_review_prompt)
        self.mcp.tool()(get_redhat_logo)
        
        # Register observability platform tools
        self.mcp.tool()(query_logs_tool)
        self.mcp.tool()(query_metrics_tool)
        self.mcp.tool()(get_metric_statistics_tool)
        self.mcp.tool()(query_anomalies_tool)
        self.mcp.tool()(query_incidents_tool)
        self.mcp.tool()(get_system_health_tool)
        self.mcp.tool()(run_ai_analysis_tool)
        self.mcp.tool()(get_trace_tool)
        self.mcp.tool()(resolve_incident_tool)
