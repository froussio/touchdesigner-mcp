"""Connection tools: wire and unwire operators."""

import logging
from typing import Any

import td_bridge as td

logger = logging.getLogger(__name__)


async def connect_nodes(
    out_op: str,
    in_op: str,
    out_index: int = 0,
    in_index: int = 0,
) -> dict[str, Any]:
    """
    Connect an output of one operator to an input of another.

    Args:
        out_op: Full path of the source operator
        in_op: Full path of the destination operator
        out_index: Output connector index (default 0)
        in_index: Input connector index (default 0)
    """
    try:
        result = await td.connect_ops(out_op, out_index, in_op, in_index)
        return {"status": "ok", "data": result}
    except Exception as e:
        logger.error("connect_nodes failed: %s", e)
        return {"status": "error", "message": str(e)}


async def disconnect_nodes(
    out_op: str,
    in_op: str,
    out_index: int = 0,
    in_index: int = 0,
) -> dict[str, Any]:
    """
    Remove a connection between two operators.

    Args:
        out_op: Full path of the source operator
        in_op: Full path of the destination operator
        out_index: Output connector index (default 0)
        in_index: Input connector index (default 0)
    """
    try:
        result = await td.disconnect_ops(out_op, out_index, in_op, in_index)
        return {"status": "ok", "data": result}
    except Exception as e:
        logger.error("disconnect_nodes failed: %s", e)
        return {"status": "error", "message": str(e)}
