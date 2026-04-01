"""
TouchDesigner Bridge — all operations via Web Server DAT on port 9980.

Every tool builds a Python snippet and POSTs it to /exec.
The Web Server DAT callback runs it inside the TD runtime and returns JSON.
"""

import asyncio
import json
import logging
from typing import Any, Optional

import httpx

logger = logging.getLogger(__name__)

WEBDAT_BASE = "http://localhost:9980"
TIMEOUT = httpx.Timeout(10.0, connect=3.0)
MAX_RETRIES = 3
RETRY_DELAY = 0.5


async def _exec(code: str) -> Any:
    """POST Python code to Web Server DAT and return parsed response."""
    last_err: Exception = RuntimeError("Unknown error")
    for attempt in range(MAX_RETRIES):
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                resp = await client.post(
                    f"{WEBDAT_BASE}/exec",
                    json={"code": code},
                )
                resp.raise_for_status()
                try:
                    return resp.json()
                except Exception:
                    return resp.text
        except httpx.ConnectError as e:
            last_err = e
            logger.warning(
                "TouchDesigner Web DAT not reachable (attempt %d/%d): %s",
                attempt + 1, MAX_RETRIES, e,
            )
            if attempt < MAX_RETRIES - 1:
                await asyncio.sleep(RETRY_DELAY * (attempt + 1))
        except httpx.HTTPStatusError as e:
            logger.error("HTTP %s: %s", e.response.status_code, e.response.text)
            raise
    raise ConnectionError(
        f"Could not reach TouchDesigner Web Server DAT after {MAX_RETRIES} attempts. "
        "Make sure TD is open and your Web Server DAT is Active on port 9980."
    ) from last_err


# ---------------------------------------------------------------------------
# Public API — mirrors original bridge interface
# ---------------------------------------------------------------------------

async def get_op(op_path: str) -> dict:
    code = f"""
import json
o = op('{op_path}')
if o is None:
    result = {{'error': 'Operator not found: {op_path}'}}
else:
    pars = {{p.name: p.eval() for p in o.pars()}}
    result = {{'path': o.path, 'type': o.OPType, 'name': o.name, 'pars': pars}}
respond(json.dumps(result))
"""
    return await _exec(code)


async def get_all_ops(parent_path: str = '/project1') -> dict:
    code = f"""
import json
ops = [{{\'path\': o.path, \'type\': o.OPType, \'name\': o.name}} for o in op(\'{parent_path}\').children]
respond(json.dumps({{'operators': ops, 'parent': '{parent_path}'}}))
"""
    return await _exec(code)


async def set_parameter(op_path: str, param: str, value: Any) -> dict:
    value_repr = json.dumps(value)
    code = f"""
import json
o = op('{op_path}')
if o is None:
    respond(json.dumps({{'error': 'Operator not found: {op_path}'}}))
else:
    try:
        p = getattr(o.par, '{param}')
        val = {value_repr}
        if isinstance(val, list):
            for i, v in enumerate(val):
                p[i].val = v
        else:
            p.val = val
        respond(json.dumps({{'ok': True, 'op': '{op_path}', 'param': '{param}', 'value': val}}))
    except AttributeError:
        respond(json.dumps({{'error': 'Parameter not found: {param}'}}))
"""
    return await _exec(code)


async def create_op(
    parent_path: str,
    op_type: str,
    name: str,
    params: Optional[dict] = None,
) -> dict:
    params_repr = json.dumps(params or {})
    code = f"""
import json
parent = op('{parent_path}')
if parent is None:
    respond(json.dumps({{'error': 'Parent not found: {parent_path}'}}))
else:
    try:
        new_op = parent.create('{op_type}', '{name}')
        params = {params_repr}
        for k, v in params.items():
            try:
                getattr(new_op.par, k).val = v
            except Exception:
                pass
        respond(json.dumps({{'ok': True, 'path': new_op.path, 'type': new_op.OPType, 'name': new_op.name}}))
    except Exception as e:
        respond(json.dumps({{'error': str(e)}}))
"""
    return await _exec(code)


async def connect_ops(
    out_op: str, out_idx: int, in_op: str, in_idx: int
) -> dict:
    code = f"""
import json
src = op('{out_op}')
dst = op('{in_op}')
if src is None:
    respond(json.dumps({{'error': 'Source not found: {out_op}'}}))
elif dst is None:
    respond(json.dumps({{'error': 'Destination not found: {in_op}'}}))
else:
    try:
        dst.inputConnectors[{in_idx}].connect(src.outputConnectors[{out_idx}])
        respond(json.dumps({{'ok': True, 'from': '{out_op}[{out_idx}]', 'to': '{in_op}[{in_idx}]'}}))
    except Exception as e:
        respond(json.dumps({{'error': str(e)}}))
"""
    return await _exec(code)


async def disconnect_ops(
    out_op: str, out_idx: int, in_op: str, in_idx: int
) -> dict:
    code = f"""
import json
dst = op('{in_op}')
if dst is None:
    respond(json.dumps({{'error': 'Operator not found: {in_op}'}}))
else:
    try:
        dst.inputConnectors[{in_idx}].disconnect()
        respond(json.dumps({{'ok': True, 'disconnected': '{in_op}[{in_idx}]'}}))
    except Exception as e:
        respond(json.dumps({{'error': str(e)}}))
"""
    return await _exec(code)


async def delete_op(op_path: str) -> dict:
    code = f"""
import json
o = op('{op_path}')
if o is None:
    respond(json.dumps({{'error': 'Operator not found: {op_path}'}}))
else:
    try:
        o.destroy()
        respond(json.dumps({{'ok': True, 'deleted': '{op_path}'}}))
    except Exception as e:
        respond(json.dumps({{'error': str(e)}}))
"""
    return await _exec(code)


async def exec_python(code: str) -> Any:
    """Execute arbitrary Python code inside TD."""
    return await _exec(code)


async def get_performance() -> dict:
    code = """
import json
info = {
    'fps': project.cookRate,
}
respond(json.dumps(info))
"""
    return await _exec(code)


async def save_project() -> dict:
    code = """
import json
try:
    project.save()
    respond(json.dumps({'ok': True, 'saved': project.name}))
except Exception as e:
    respond(json.dumps({'error': str(e)}))
"""
    return await _exec(code)


async def get_project_info() -> dict:
    code = """
import json
ops = [{'path': o.path, 'type': o.OPType, 'name': o.name} for o in op('/project1').children]
respond(json.dumps({
    'project': project.name,
    'file': project.folder + '/' + project.name,
    'fps': project.cookRate,
    'operators': ops,
}))
"""
    return await _exec(code)
