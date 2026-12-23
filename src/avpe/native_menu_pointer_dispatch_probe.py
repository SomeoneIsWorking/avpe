"""Proof policy for dispatch-bound native menu pointer motion."""

import json
import time
from pathlib import Path

from avpe.control_http import request_json
from avpe.guest_symbols import guest_hex
from avpe.menu_probe import (
    await_deferred_call,
    await_dispatched_pointer_motion,
    menu_pointer_state,
    menu_state,
)

MENU_POINTER_TARGETS = {
    "0x012e85a0": (0.7, 0.4),
    "0x015afa70": (280.0 / 639.0, 378.0 / 447.0),
}
MENU_SCREEN_WIDTH = 639.0
MENU_SCREEN_HEIGHT = 447.0


def _move_through_dispatch(
    port: int,
    deadline: float,
    normalized_x: float,
    normalized_y: float,
) -> tuple[dict[str, object], dict[str, object], dict[str, object]]:
    status, response, detail = request_json(
        port, "POST", "/input/menu-pointer-dispatch", {"x": normalized_x, "y": normalized_y}
    )
    pointer_id = response.get("dispatch_pointer_id") if response is not None else None
    if (
        status != 202
        or response is None
        or response.get("deferred") is not True
        or not isinstance(pointer_id, int)
        or isinstance(pointer_id, bool)
        or pointer_id <= 0
    ):
        raise RuntimeError(
            "native menu pointer dispatch was not queued through game input: "
            f"HTTP {status}: {detail}"
        )
    for field, expected in (
        ("screen_x", normalized_x * MENU_SCREEN_WIDTH),
        ("screen_y", normalized_y * MENU_SCREEN_HEIGHT),
    ):
        if abs(float(response.get(field, float("inf"))) - expected) > 0.05:
            raise RuntimeError(
                f"native menu pointer dispatch returned unexpected {field}: {response}"
            )

    dispatch = await_dispatched_pointer_motion(port, deadline, pointer_id)
    expected_position = {
        "menu_x": normalized_x * MENU_SCREEN_WIDTH,
        "menu_y": normalized_y * MENU_SCREEN_HEIGHT,
    }
    state: dict[str, object] | None = None
    last_detail = "not sampled"
    while time.monotonic() < deadline:
        state_status, state, last_detail = menu_pointer_state(port)
        if state_status != 200 or state is None:
            time.sleep(0.05)
            continue
        if response.get("pointer") == state.get("pointer") and all(
            abs(float(state.get(field, float("inf"))) - expected) <= 0.05
            for field, expected in expected_position.items()
        ):
            return response, dispatch, state
        time.sleep(0.05)
    raise RuntimeError(
        "dispatched menu pointer injection did not apply its coordinates: "
        f"move={response}, dispatch={dispatch}, state={state}, detail={last_detail}"
    )


def _activate_focused_pointer(
    port: int, deadline: float
) -> tuple[dict[str, object], dict[str, object]]:
    status, response, detail = request_json(port, "POST", "/input/menu-pointer-activate", {})
    if (
        status != 202
        or response is None
        or response.get("deferred") is not True
        or int(response.get("deferred_call_id", 0)) <= 0
        or response.get("handler") != guest_hex("Input_Action__10GfsPointerFP10CInputData")
    ):
        raise RuntimeError(
            "dispatched menu pointer activation was not queued through game input: "
            f"HTTP {status}: {detail}"
        )
    completion = await_deferred_call(
        port, deadline, int(response["deferred_call_id"]), "dispatched menu pointer activation"
    )
    return response, completion


def _target_for_menu(source_menu: dict[str, object]) -> tuple[float, float]:
    menu = source_menu.get("menu")
    if not isinstance(menu, str):
        raise TypeError(f"dispatched menu pointer source has no menu identity: {source_menu}")
    target = MENU_POINTER_TARGETS.get(menu.lower())
    if target is None:
        raise RuntimeError(
            f"no grounded dispatched pointer target for menu {menu}: {source_menu}"
        )
    return target


def _source_menu(port: int) -> dict[str, object]:
    source_status, source_menu, source_detail = menu_state(port)
    if source_status != 200 or source_menu is None:
        raise RuntimeError(
            "native dispatched menu pointer source menu returned "
            f"HTTP {source_status}: {source_detail}"
        )
    return source_menu


def _dispatch_dispatched_menu_pointer_at(
    port: int, deadline: float, source_menu: dict[str, object] | None, screen_x: float, screen_y: float
) -> dict[str, object]:
    move, dispatch, state = _move_through_dispatch(
        port, deadline, screen_x / MENU_SCREEN_WIDTH, screen_y / MENU_SCREEN_HEIGHT)
    proof = {"move": move, "dispatch": dispatch, "state": state}
    if source_menu is not None:
        proof["source_menu"] = source_menu
    return proof


def dispatch_dispatched_menu_pointer_at(
    port: int, deadline: float, screen_x: float, screen_y: float
) -> dict[str, object]:
    """Move through the game's input dispatch to one native render coordinate."""
    if not 0.0 <= screen_x <= MENU_SCREEN_WIDTH or not 0.0 <= screen_y <= MENU_SCREEN_HEIGHT:
        raise ValueError(
            "dispatched menu pointer coordinate is outside the native render bounds: "
            f"({screen_x}, {screen_y})")
    return _dispatch_dispatched_menu_pointer_at(port, deadline, None, screen_x, screen_y)


def _require_pointer_focus(proof: dict[str, object], description: str) -> dict[str, object]:
    state = proof["state"]
    assert isinstance(state, dict)
    focus = state.get("before")
    if not isinstance(focus, dict) or focus.get("focus_object") == "0x00000000":
        raise RuntimeError(
            f"dispatched menu pointer did not focus {description}: "
            f"move={proof['move']}, dispatch={proof['dispatch']}, state={state}"
        )
    return proof


def focus_dispatched_menu_pointer_at(
    port: int, deadline: float, screen_x: float, screen_y: float
) -> dict[str, object]:
    """Focus a menu item at a measured native render coordinate."""
    return _require_pointer_focus(
        dispatch_dispatched_menu_pointer_at(port, deadline, screen_x, screen_y),
        f"native render coordinate ({screen_x}, {screen_y})")


def focus_dispatched_menu_pointer(port: int, deadline: float) -> dict[str, object]:
    source_menu = _source_menu(port)
    screen_x, screen_y = _target_for_menu(source_menu)
    return _require_pointer_focus(
        _dispatch_dispatched_menu_pointer_at(
            port, deadline, source_menu,
            screen_x * MENU_SCREEN_WIDTH, screen_y * MENU_SCREEN_HEIGHT),
        "the measured Save Game button")


def activate_focused_dispatched_menu_pointer(port: int, deadline: float) -> dict[str, object]:
    """Activate the item focused by ``focus_dispatched_menu_pointer``."""
    activation, completion = _activate_focused_pointer(port, deadline)
    return {"activation": activation, "completion": completion}


def probe_native_menu_pointer_dispatch(
    port: int, deadline: float, output_dir: Path
) -> dict[str, object]:
    proof = focus_dispatched_menu_pointer(port, deadline)
    proof.update(activate_focused_dispatched_menu_pointer(port, deadline))
    (output_dir / "menu-pointer-dispatch-proof.json").write_text(
        json.dumps(proof, indent=2, sort_keys=True) + "\n"
    )
    return proof
