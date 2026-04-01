"""Operator CRUD tools: create, delete, get/set parameters."""

import logging
from typing import Any, Optional

import td_bridge as td

logger = logging.getLogger(__name__)


async def create_operator(
    parent_path: str,
    op_type: str,
    name: str,
    params: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Create a new operator inside TouchDesigner.

    Args:
        parent_path: Network path of the parent container (e.g. "/project1")
        op_type: TD operator type string (e.g. "moviefilein", "audioin",
                 "noise", "geo", "glsl", "null", "merge", "select", ...)
        name: Name to give the new operator
        params: Optional dict of {param_name: value} to set on creation

    Returns:
        Dict with status and created operator info
    """
    try:
        result = await td.create_op(parent_path, op_type, name, params)
        return {"status": "ok", "data": result}
    except Exception as e:
        logger.error("create_operator failed: %s", e)
        return {"status": "error", "message": str(e)}


async def delete_operator(op_path: str) -> dict[str, Any]:
    """
    Delete an operator from the network.

    Args:
        op_path: Full path to the operator (e.g. "/project1/noiseTOP1")
    """
    try:
        result = await td.delete_op(op_path)
        return {"status": "ok", "data": result}
    except Exception as e:
        logger.error("delete_operator failed: %s", e)
        return {"status": "error", "message": str(e)}


async def set_parameter(op_path: str, param: str, value: Any) -> dict[str, Any]:
    """
    Set a parameter value on an operator.

    Args:
        op_path: Full path to the operator
        param: Parameter name (e.g. "tx", "level", "file", "glsl")
        value: New value (string, int, float, or list for multi-component pars)
    """
    try:
        result = await td.set_parameter(op_path, param, value)
        return {"status": "ok", "data": result}
    except Exception as e:
        logger.error("set_parameter failed: %s", e)
        return {"status": "error", "message": str(e)}


async def get_parameter(op_path: str, param: str) -> dict[str, Any]:
    """
    Read the current value of a parameter from an operator.

    Args:
        op_path: Full path to the operator
        param: Parameter name to read
    """
    try:
        op_info = await td.get_op(op_path)
        # Banana API returns op info; extract the param
        params = op_info.get("pars", op_info)
        value = params.get(param) if isinstance(params, dict) else op_info
        return {"status": "ok", "op": op_path, "param": param, "value": value}
    except Exception as e:
        logger.error("get_parameter failed: %s", e)
        return {"status": "error", "message": str(e)}
