"""Synchronous live capture of the AVP:E prompt render dispatch and bounds.

Composes the grounded pause-menu probe with the AVPE::NativeMeshBoundsTrace
diagnostic route entirely within one control-test process, so the arm/poll/
capture sequence never depends on a follow-up HTTP call arriving after the
VM has already shut down. It also captures a same-frame /snap screenshot
between the last observed call and stopping the trace, so the guest-space rects
and the 640x480 screen image can be correlated against the same live geometry
rather than a separate capture/frame.

The live pause-menu object tree supplies the Select/Back items' own image
resources, and those are the only resources the observer is armed with, so a
zero match count means the prompt icon was not drawn through this dispatch
rather than that a bounded table filled up first.
"""

import struct
import time
from collections.abc import Callable
from pathlib import Path

from avpe.control_http import request_json
from avpe.guest_symbols import guest
from avpe.menu_probe import capture_menu_snapshot
from avpe.native_guest_buffer import read_guest_buffer
from avpe.native_pause_probe import probe_gameplay_pause_menu
from avpe.ps2_submesh_stream import STREAM_HEADER_SIZE, decode_submesh_stream, packet_size

# GMenuItem/GMenu layout shared with NativeMenuItems.cpp's ReadMenuDescendants
# and OBJECT_NAME_OFFSET. GMenuItem::Redraw attaches this item's image resource
# to the CRender embedded at GMenuItem+0x70, which is the icon the renderer
# draws for the item.
_FIRST_CHILD_OFFSET = 0x08
_NEXT_SIBLING_OFFSET = 0x10
_OBJECT_NAME_OFFSET = 0x1C
_IMAGE_RESOURCE_OFFSET = 0xF0
_MAIN_SELECT_BUTTON_NAME_HASH = 0x6449F1DE
_MAIN_BACK_BUTTON_NAME_HASH = 0x36D11C7B
_MAX_MENU_OBJECTS = 256
# Luminance that separates the light button sprite from the dark mission HUD.
_SPRITE_LUMINANCE = 96


def _guest_word(port: int, address: int) -> int:
    return struct.unpack("<I", bytes.fromhex(read_guest_buffer(port, address, 4)))[0]


def _guest_float(port: int, address: int) -> float:
    return struct.unpack("<f", bytes.fromhex(read_guest_buffer(port, address, 4)))[0]


# CWindowData = WorkSpace + 0x8C0, so window i lives at 0x003C66A0 + i * 0x210. SetViewport
# writes the viewport rect as floats at +0x1C0..+0x1CC as left, right, top, bottom.
_WINDOW_DATA_BASE = guest("WorkSpace") + guest("VertexWorkSpace_Windows")
_WINDOW_DATA_STRIDE = 0x210
_WINDOW_COUNT = 9
_CURRENT_WINDOW = guest("WorkSpace") + guest("VertexWorkSpace_pCurrentWindow")
_VIEWPORT_RECT_OFFSET = 0x1C0


# CRendPS2Mesh+0x4C points at its submesh record; the record's +0x10 is the
# per-submesh stream pointer array PS2ProcessVerts indexes.
_MESH_SUBMESH_RECORD_OFFSET = 0x4C
_SUBMESH_STREAM_ARRAY_OFFSET = 0x10


def read_prompt_vertices(port: int, mesh: int) -> dict[str, object]:
    """Decode the vertex stream VU1 receives for a prompt mesh's first submesh."""
    record = _guest_word(port, mesh + _MESH_SUBMESH_RECORD_OFFSET)
    stream_address = _guest_word(port, _guest_word(port, record + _SUBMESH_STREAM_ARRAY_OFFSET))
    header = bytes.fromhex(read_guest_buffer(port, stream_address, STREAM_HEADER_SIZE))
    raw = bytes.fromhex(read_guest_buffer(port, stream_address, packet_size(header)))
    stream = decode_submesh_stream(raw)
    y_min, y_max = stream.y_extent()
    return {
        "stream": f"0x{stream_address:08X}",
        "scale": list(stream.scale),
        "y_min": y_min,
        "y_max": y_max,
        "vertices": [
            {"position": list(vertex.position), "u": vertex.u, "v": vertex.v}
            for vertex in stream.vertices
        ],
    }


def read_window_viewports(port: int) -> dict[str, object]:
    """The live per-window viewport rect, which says which vertical space a draw is placed in.

    BeginLayer scales normalised layer rects X by 640 and Y by 480, while the framebuffer
    is 640x448, so a window height of 480 versus 448 is what decides whether a draw is
    displaced by height_fraction * 32 pixels.
    """
    viewports = []
    for index in range(_WINDOW_COUNT):
        base = _WINDOW_DATA_BASE + index * _WINDOW_DATA_STRIDE + _VIEWPORT_RECT_OFFSET
        left = _guest_float(port, base)
        right = _guest_float(port, base + 4)
        top = _guest_float(port, base + 8)
        bottom = _guest_float(port, base + 12)
        viewports.append(
            {
                "window": index,
                "left": left,
                "right": right,
                "top": top,
                "bottom": bottom,
                "width": right - left,
                "height": bottom - top,
            }
        )
    return {
        "current_window": _guest_word(port, _CURRENT_WINDOW),
        "viewports": viewports,
    }


def identify_select_back_meshes(port: int, menu_address: int) -> dict[str, dict[str, str]]:
    """Walk the live menu tree and return the Select/Back items' image objects.

    Each image resource is reported with the object's own vtable pointer so a
    captured draw can be identified by which CRend* primitive draws it, not only
    by address.
    """
    pending = [menu_address]
    visited: set[int] = set()
    meshes: dict[str, dict[str, str]] = {}
    while pending and len(visited) < _MAX_MENU_OBJECTS:
        first_child = _guest_word(port, pending.pop() + _FIRST_CHILD_OFFSET)
        node = first_child
        while node != 0 and node not in visited and len(visited) < _MAX_MENU_OBJECTS:
            visited.add(node)
            name_hash = _guest_word(port, node + _OBJECT_NAME_OFFSET)
            if name_hash in (_MAIN_SELECT_BUTTON_NAME_HASH, _MAIN_BACK_BUTTON_NAME_HASH):
                name = "select" if name_hash == _MAIN_SELECT_BUTTON_NAME_HASH else "back"
                resource = _guest_word(port, node + _IMAGE_RESOURCE_OFFSET)
                meshes[name] = {
                    "mesh": f"0x{resource:08X}",
                    "vtable": f"0x{_guest_word(port, resource):08X}",
                }
            pending.append(node)
            node = _guest_word(port, node + _NEXT_SIBLING_OFFSET)
    return meshes


def _correlate(stop_body: dict, select_back_meshes: dict[str, dict[str, str]]) -> dict[str, object]:
    """Match the admitted live observations against the menu items' own resources."""
    wanted = {entry["mesh"].upper(): name for name, entry in select_back_meshes.items()}
    dispatches: dict[str, object] = {}
    rects: dict[str, list[object]] = {}
    for dispatch in stop_body.get("dispatches", []):
        name = wanted.get(str(dispatch.get("resource", "")).upper())
        if name is not None:
            dispatches[name] = dispatch
    for sample in stop_body.get("samples", []):
        name = wanted.get(str(sample.get("bounds_object", "")).upper())
        if name is not None:
            rects.setdefault(name, []).append(sample)
    return {"dispatch": dispatches, "rect": rects}


# Accumulate rects across many frames before capturing, so a moving or animated
# prompt shows up as several distinct rects rather than one.
_MIN_MATCHED_RECTS = 40


# CRendAPI::GetResolution's RECT {0, 0, width, height}; the culling rects are in this space.
_RESOLUTION_WIDTH = guest("theResolution_847") + guest("Resolution_right")
_RESOLUTION_HEIGHT = guest("theResolution_847") + guest("Resolution_bottom")


def measure_drawn_glyphs(
    bitmap: bytes, rects: dict[str, list[dict[str, object]]], framebuffer_height: int
) -> dict[str, object]:
    """Locate each prompt glyph in the same-frame snapshot.

    The guest's declared culling box is not the placement box, so the drawn
    extent is measured from the captured frame instead of assumed. The prompt
    glyphs are red-dominant (the orange button marks), while the mission HUD
    behind them is blue-green water, so red exceeding blue isolates them. The
    label text under each glyph is near-neutral and is excluded.
    """
    offset = struct.unpack_from("<I", bitmap, 10)[0]
    width, height = struct.unpack_from("<ii", bitmap, 18)
    if struct.unpack_from("<H", bitmap, 28)[0] != 24 or width <= 0 or height <= 0:
        raise RuntimeError("prompt glyph measurement needs a 24-bit BMP snapshot")
    # BMP rows are bottom-up and padded to a 4-byte boundary.
    stride = (width * 3 + 3) & ~3

    def sprite_pixel(x: int, y: int) -> bool:
        """The button sprite is a light grey disc with a coloured mark; the HUD
        behind it is dark water, so luminance isolates the whole sprite rather
        than only its coloured interior."""
        row = height - 1 - y
        base = offset + row * stride + x * 3
        blue, green, red = bitmap[base], bitmap[base + 1], bitmap[base + 2]
        return (red * 299 + green * 587 + blue * 114) // 1000 >= _SPRITE_LUMINANCE

    measured: dict[str, object] = {}
    for name, entries in rects.items():
        if not entries:
            continue
        culling = entries[0]
        # The culling box matches the drawn column, so search its own x-range.
        # Bound the search to the prompt row: red-dominant mission-HUD detail
        # (a Predator's eyes) sits far above the prompt band.
        x_lo = max(0, int(culling["xmin"]) - 8)
        x_hi = min(width, int(culling["xmax"]) + 8)
        y_lo = max(0, int(culling["ymin"]) * height // framebuffer_height - 16)
        y_hi = min(height, int(culling["ymax"]) * height // framebuffer_height + 48)
        rows: dict[int, list[int]] = {}
        for y in range(y_lo, y_hi):
            hits = [x for x in range(x_lo, x_hi) if sprite_pixel(x, y)]
            if hits:
                rows[y] = hits
        if not rows:
            continue
        top, bottom = min(rows), max(rows)
        columns = [x for hits in rows.values() for x in hits]
        measured[name] = {
            "drawn_xmin": min(columns),
            "drawn_ymin": top,
            "drawn_xmax": max(columns),
            "drawn_ymax": bottom,
            "culling_xmin": culling["xmin"],
            "culling_ymin": culling["ymin"],
            "culling_xmax": culling["xmax"],
            "culling_ymax": culling["ymax"],
            # /snap is aspect-stretched to the display height, so map rows back to
            # the framebuffer the culling rect is measured in.
            "drawn_ymin_framebuffer": top * framebuffer_height / height,
            "drawn_ymax_framebuffer": bottom * framebuffer_height / height,
            "vertical_offset_framebuffer": top * framebuffer_height / height - int(culling["ymin"]),
            "glyph_height": bottom - top + 1,
        }
    return measured


def probe_native_mesh_bounds(
    port: int,
    deadline: float,
    output_dir: Path,
    capture: Callable[[Path], Path] | None = None,
) -> dict[str, object]:
    """Press Start into the pause menu, then arm/capture/stop the render trace.

    With a window, `capture` also records the presented frame, prompt key caps included.
    """
    pause = probe_gameplay_pause_menu(port, deadline)

    menu_address_text = pause["menu"].get("menu") if isinstance(pause.get("menu"), dict) else None
    if not isinstance(menu_address_text, str):
        raise RuntimeError(f"pause probe did not report a live menu address: {pause}")
    select_back_meshes = identify_select_back_meshes(port, int(menu_address_text, 16))
    if "select" not in select_back_meshes or "back" not in select_back_meshes:
        raise RuntimeError(
            f"could not identify both Select and Back image resources: {select_back_meshes}"
        )
    resources = [entry["mesh"] for entry in select_back_meshes.values()]

    start_status, start_body, start_detail = request_json(
        port, "POST", "/mesh/bounds-trace", {"resources": resources}
    )
    if start_status != 200 or start_body is None:
        raise RuntimeError(
            f"could not arm the native render trace: HTTP {start_status}: {start_detail}"
        )

    last_snapshot = start_body
    while time.monotonic() < deadline:
        status, snapshot, detail = request_json(port, "GET", "/mesh/bounds-trace", {})
        if status != 200 or snapshot is None:
            raise RuntimeError(f"could not poll the native render trace: HTTP {status}: {detail}")
        last_snapshot = snapshot
        if int(snapshot.get("matched_rects", 0)) >= _MIN_MATCHED_RECTS:
            break
        time.sleep(0.05)

    snapshot_sha256 = capture_menu_snapshot(port, "mesh-bounds-snap.bmp", output_dir)
    placement_status, placement, placement_detail = request_json(port, "GET", "/prompt/placement", {})
    if placement_status != 200 or placement is None:
        raise RuntimeError(
            f"could not read the prompt placement: HTTP {placement_status}: {placement_detail}"
        )

    presented = capture(output_dir / "presented-pause.png") if capture is not None else None

    stop_status, stop_body, stop_detail = request_json(
        port, "POST", "/mesh/bounds-trace/stop", {}
    )
    if stop_status != 200 or stop_body is None:
        raise RuntimeError(f"could not stop the native render trace: HTTP {stop_status}: {stop_detail}")

    if int(stop_body.get("observed_dispatches", 0)) == 0:
        raise RuntimeError(
            "no CRender draws were observed at all, so the pause menu never reached "
            f"CRender::Display: {select_back_meshes}; last_snapshot={last_snapshot}"
        )

    matches = _correlate(stop_body, select_back_meshes)
    snapshot_path = output_dir / "mesh-bounds-snap.bmp"
    return {
        "pause_menu": pause,
        "select_back_meshes": select_back_meshes,
        "mesh_bounds": stop_body,
        "select_back_matches": matches,
        "framebuffer": [_guest_word(port, _RESOLUTION_WIDTH), _guest_word(port, _RESOLUTION_HEIGHT)],
        "drawn_glyphs": measure_drawn_glyphs(
            snapshot_path.read_bytes(), matches["rect"], _guest_word(port, _RESOLUTION_HEIGHT)
        ),
        "window_viewports": read_window_viewports(port),
        "prompt_placement": placement,
        "presented_frame": None if presented is None else str(presented),
        "prompt_vertices": {
            name: read_prompt_vertices(port, int(entry["mesh"], 16))
            for name, entry in select_back_meshes.items()
        },
        "same_frame_snapshot": {
            "path": str(snapshot_path),
            "sha256": snapshot_sha256,
        },
    }