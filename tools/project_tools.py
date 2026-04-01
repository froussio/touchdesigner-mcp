"""Project-level tools: info, performance, save."""

import logging
from typing import Any

import td_bridge as td

logger = logging.getLogger(__name__)


async def get_project_info() -> dict[str, Any]:
    """Return full OP tree, network structure, and project stats."""
    try:
        info = await td.get_project_info()
        return {"status": "ok", "data": info}
    except Exception as e:
        logger.error("get_project_info failed: %s", e)
        return {"status": "error", "message": str(e)}


async def get_performance() -> dict[str, Any]:
    """Return real-time FPS, cook times, GPU/CPU stats."""
    try:
        perf = await td.get_performance()
        return {"status": "ok", "data": perf}
    except Exception as e:
        logger.error("get_performance failed: %s", e)
        return {"status": "error", "message": str(e)}


async def save_project() -> dict[str, Any]:
    """Save the current .toe file."""
    try:
        result = await td.save_project()
        return {"status": "ok", "data": result}
    except Exception as e:
        logger.error("save_project failed: %s", e)
        return {"status": "error", "message": str(e)}
