# =============================================================================
# simple-pov-mcp-app — a tiny Model Context Protocol (MCP) server
# =============================================================================
# The Scenario-6 artifact: a REAL, network-deployable MCP server (not a CLI tool,
# not a one-shot binary). It serves MCP over STREAMABLE HTTP so it can run as a
# normal Kubernetes Deployment behind a Service — exactly how you'd ship an
# internal MCP server for your org's agents to call.
#
# Built with FastMCP (the official `mcp` Python SDK). Two trivial tools prove it
# works end-to-end; the point of the scenario is the PLATFORM treatment (governed
# build template -> push to ECR + HAR -> governed deploy stage template -> EKS),
# not the tools themselves.
#
# The version is read from the VERSION file packaged in the image, so the running
# pod reports the same version the pipeline built/tagged.
# =============================================================================
import os

from mcp.server.fastmcp import FastMCP
from starlette.responses import PlainTextResponse


def _read_version() -> str:
    here = os.path.dirname(__file__)
    try:
        with open(os.path.join(here, "VERSION")) as fh:
            return fh.read().strip()
    except FileNotFoundError:
        return "dev"


VERSION = _read_version()

# host/port are passed to the underlying uvicorn server for streamable-http.
# Listen on 0.0.0.0:8080 so the K8s Service can reach the pod. The MCP endpoint
# is served at /mcp by default.
# TODO: VERIFY against your pinned `mcp` version — host/port kwargs + the
# streamable-http transport require a recent SDK (>= ~1.9). Older versions used
# `sse_app()` / different kwargs.
mcp = FastMCP("santander-pov-mcp", host="0.0.0.0", port=8080)


@mcp.tool()
def get_version() -> str:
    """Return the deployed MCP server version (proves which build is running)."""
    return VERSION


@mcp.tool()
def echo(text: str) -> str:
    """Echo back the provided text — a trivial tool to prove tool calls work."""
    return text


# A plain HTTP health endpoint for the K8s readiness/liveness probes. The MCP
# protocol endpoint (/mcp) expects an MCP handshake, so it's unsuitable as a
# probe target — this gives kubelet a simple 200 to check.
# TODO: VERIFY `@mcp.custom_route` exists in your pinned SDK version; if not,
# mount the FastMCP app under a Starlette app that adds this route.
@mcp.custom_route("/healthz", methods=["GET"])
async def healthz(_request):
    return PlainTextResponse("ok")


if __name__ == "__main__":
    # streamable-http = the modern, single-endpoint HTTP transport (supersedes the
    # older HTTP+SSE two-endpoint transport). Serves MCP at http://<pod>:8080/mcp.
    mcp.run(transport="streamable-http")
