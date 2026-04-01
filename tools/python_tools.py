"""Python execution tool — run arbitrary code inside TouchDesigner."""

import logging
from typing import Any

import td_bridge as td

logger = logging.getLogger(__name__)


async def execute_python(code: str) -> dict[str, Any]:
    """
    Execute arbitrary Python code inside the TouchDesigner runtime.

    This gives full access to the TD Python API:
      op(), me, project, ui, app, tdu, absTime, etc.

    Tries Banana API first (port 29980), falls back to Web DAT (port 9980).

    Args:
        code: Valid Python code string to run inside TD

    Returns:
        Dict with status and any output/return value from TD
    """
    try:
        result = await td.exec_python(code)
        return {"status": "ok", "result": result}
    except Exception as e:
        logger.error("execute_python failed: %s", e)
        return {"status": "error", "message": str(e)}
