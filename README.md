# simple-pov-mcp-app

A tiny **Model Context Protocol (MCP) server** — a *real, network-deployable*
service (not a CLI tool or one-shot binary). It serves MCP over **streamable
HTTP** so it runs as an ordinary Kubernetes Deployment behind a Service, exactly
how you'd ship an internal MCP server for your org's agents to call.

```
VERSION              0.1.0   (read at runtime AND by the pipeline for the image tag)
server.py            FastMCP server on :8080
                       /mcp      -> MCP streamable-HTTP endpoint
                       /healthz  -> plain 200 for K8s probes
                     tools: get_version(), echo(text)
Dockerfile           python:3.12-slim, non-root, EXPOSE 8080
```

Built with the official `mcp` Python SDK (FastMCP).

## Run locally
```bash
pip install -r requirements.txt
python server.py            # serves MCP at http://localhost:8080/mcp
curl localhost:8080/healthz # -> ok
```
