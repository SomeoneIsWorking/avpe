#!/usr/bin/env python3
"""Run AVPE control tests without a native window or audio device."""

import argparse
import json
import os
import secrets
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

from avpe.build import BuildError, prepare_control_test
from avpe.cli import load_env
from avpe.control_test import (
    EXPECTED_SERIAL,
    build_argv,
    build_environment,
    find_bios,
    status_is_verified,
)
from avpe.control_http import read_status, request_shutdown
from avpe.memory_card_probe import (
    await_memory_card_ready,
    drain_memory_card_writes,
    prepare_memory_card_probe,
)
from avpe.native_asset_probe import (
    await_asset_byte_trace,
    await_load_timing,
    await_native_stream_reads,
    capture_iso_oracle,
    probe_native_asset_cache,
    probe_native_assets,
    probe_native_cdvd_state_recovery,
    probe_native_asset_guest_reset,
    probe_native_ioman_state_recovery,
    probe_native_movie_reads,
    probe_native_stream_reads,
    write_asset_byte_trace,
)
from avpe.virtual_display import VirtualDisplay
from avpe.native_assets import (
    NativeAssetError,
    manifest_sha256,
    provision_native_assets,
)
from avpe.pcsx2_config import ensure_test_config

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "scratch" / "control-test" / "pcsx2-home"
LOG_DIR = ROOT / "scratch" / "control-test" / "logs"
NATIVE_ASSET_DIR = ROOT / "scratch" / "native-assets"


def stop_process_group(proc: subprocess.Popen[bytes]) -> None:
    if proc.poll() is not None:
        return
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait()


def reserve_port(requested: int) -> tuple[int, socket.socket]:
    reservation = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    reservation.bind(("127.0.0.1", requested))
    return reservation.getsockname()[1], reservation


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=30.0)
    parser.add_argument("--statefile", type=Path)
    parser.add_argument(
        "--memory-card-source",
        type=Path,
        help="copy a formatted PS2 card into the isolated profile and report byte changes",
    )
    parser.add_argument(
        "--use-native-assets",
        action="store_true",
        help="provision and admit the native asset store for an otherwise manual control run",
    )
    parser.add_argument("--probe-native-assets", action="store_true",
                        help="prove AVP:E asset opens reach the title-specific IOP boundary")
    parser.add_argument("--probe-native-asset-reads", action="store_true",
                        help="prove TBF reads use the validated host store while bootstrap remains optical")
    parser.add_argument("--probe-native-asset-cache", action="store_true",
                        help="prove native reads populate the bounded host asset cache")
    parser.add_argument("--probe-native-movie-reads", action="store_true",
                        help="prove a complete native EALOGO.PSS lifecycle; requires a clean boot and --memory-card-source")
    parser.add_argument("--probe-native-stream-reads", action="store_true",
                        help="prove native STREAMS sector reads; requires a clean boot and --memory-card-source")
    parser.add_argument("--probe-native-ioman-state-recovery", action="store_true",
                        help="prove a live native descriptor survives save/load; requires a clean boot and --memory-card-source")
    parser.add_argument("--probe-native-cdvd-state-recovery", action="store_true",
                        help="prove a native CDVD mapping survives save/load; requires a clean boot and --memory-card-source")
    parser.add_argument("--probe-native-asset-reset", choices=("ioman", "cdvd"),
                        help="prove native guest state cleanup across a real in-process reset; requires a clean boot and --memory-card-source")
    parser.add_argument("--probe-asset-byte-trace", choices=("oracle", "native"),
                        help="capture bounded optical or native SHA-256 chunks from a clean boot")
    parser.add_argument("--asset-byte-trace-output", type=Path,
                        help="write --probe-asset-byte-trace JSON to this scratch path")
    parser.add_argument("--probe-load-timing", choices=("oracle", "native"),
                        help="capture the grounded startup load interval from a clean boot")
    parser.add_argument("--load-timing-output", type=Path,
                        help="write --probe-load-timing JSON to this scratch path")
    parser.add_argument("--http-port", type=int, default=0,
                        help="control port; zero allocates an available loopback port")
    parser.add_argument("--window", action="store_true",
                        help="present to a window on a private Xvfb display so probes can "
                        "capture the presented frame")
    parser.add_argument("--hold-open", action="store_true",
                        help="do not shut down after requested probes complete; "
                        "keep serving HTTP until --seconds elapses, for manual "
                        "follow-up requests against a still-live VM")
    args = parser.parse_args()

    if args.seconds <= 0:
        parser.error("--seconds must be greater than zero")
    if not 0 <= args.http_port <= 65535:
        parser.error("--http-port must be between 0 and 65535")
    if args.statefile is not None and not args.statefile.is_file():
        parser.error(f"--statefile is not a file: {args.statefile}")
    if args.memory_card_source is not None and not args.memory_card_source.is_file():
        parser.error(f"--memory-card-source is not a file: {args.memory_card_source}")
    native_asset_probe_count = sum((
        args.probe_native_assets,
        args.probe_native_asset_reads,
        args.probe_native_asset_cache,
        args.probe_native_movie_reads,
        args.probe_native_stream_reads,
        args.probe_native_ioman_state_recovery,
        args.probe_native_cdvd_state_recovery,
        bool(args.probe_native_asset_reset),
    ))
    if native_asset_probe_count > 1:
        parser.error("choose only one native asset probe")
    if args.probe_native_movie_reads and args.statefile is not None:
        parser.error("--probe-native-movie-reads requires a clean boot without --statefile")
    if args.probe_native_movie_reads and args.memory_card_source is None:
        parser.error("--probe-native-movie-reads requires --memory-card-source until native saves replace the card path")
    if args.probe_native_stream_reads and args.statefile is not None:
        parser.error("--probe-native-stream-reads requires a clean boot without --statefile")
    if args.probe_native_stream_reads and args.memory_card_source is None:
        parser.error("--probe-native-stream-reads requires --memory-card-source until native saves replace the card path")
    native_recovery_requested = (
        args.probe_native_ioman_state_recovery
        or args.probe_native_cdvd_state_recovery
    )
    if native_recovery_requested and args.statefile is not None:
        parser.error("native asset recovery probes require a clean boot without --statefile")
    if native_recovery_requested and args.memory_card_source is None:
        parser.error("native asset recovery probes require --memory-card-source until native saves replace the card path")
    if args.probe_native_asset_reset and args.statefile is not None:
        parser.error("--probe-native-asset-reset requires a clean boot without --statefile")
    if args.probe_native_asset_reset and args.memory_card_source is None:
        parser.error("--probe-native-asset-reset requires --memory-card-source until native saves replace the card path")
    if args.probe_asset_byte_trace and args.statefile is not None:
        parser.error("--probe-asset-byte-trace requires a clean boot without --statefile")
    if args.probe_asset_byte_trace and args.memory_card_source is None:
        parser.error("--probe-asset-byte-trace requires --memory-card-source until native saves replace the card path")
    if args.asset_byte_trace_output is not None and not args.probe_asset_byte_trace:
        parser.error("--asset-byte-trace-output requires --probe-asset-byte-trace")
    if args.probe_load_timing and args.statefile is not None:
        parser.error("--probe-load-timing requires a clean boot without --statefile")
    if args.probe_load_timing and args.memory_card_source is None:
        parser.error("--probe-load-timing requires --memory-card-source until native saves replace the card path")
    if args.load_timing_output is not None and not args.probe_load_timing:
        parser.error("--load-timing-output requires --probe-load-timing")
    if args.probe_load_timing and (native_asset_probe_count or args.probe_asset_byte_trace):
        parser.error("--probe-load-timing must run without other asset probes or byte tracing")
    probe_requested = (
        args.probe_native_assets
        or args.probe_native_asset_reads
        or args.probe_native_asset_cache
        or args.probe_native_movie_reads
        or args.probe_native_stream_reads
        or native_recovery_requested
        or args.probe_native_asset_reset
        or args.probe_asset_byte_trace
        or args.probe_load_timing
    )

    try:
        pcsx2 = prepare_control_test(ROOT)
    except BuildError as error:
        print(f"FATAL control-test preparation failed: {error}", file=sys.stderr)
        return 2

    project_env = load_env()
    chd = Path(project_env.get("AVPE_CHD", ""))
    bios = find_bios(project_env.get("AVPE_BIOS_DIR", ""), args.statefile)
    if not chd.is_file():
        print(f"FATAL AVPE_CHD missing or invalid: {chd}", file=sys.stderr)
        return 2
    if bios is None:
        print("FATAL no usable BIOS in AVPE_BIOS_DIR", file=sys.stderr)
        return 2

    native_asset_root: Path | None = None
    native_asset_manifest_sha256: str | None = None
    if (args.use_native_assets or args.probe_native_asset_reads
            or args.probe_native_asset_cache
            or args.probe_native_movie_reads
            or args.probe_native_stream_reads
            or native_recovery_requested
            or args.probe_native_asset_reset
            or args.probe_asset_byte_trace
            or args.probe_load_timing == "native"):
        try:
            native_asset_root = provision_native_assets(chd, NATIVE_ASSET_DIR)
            native_asset_manifest_sha256 = manifest_sha256(native_asset_root)
        except (NativeAssetError, OSError) as error:
            print(f"FATAL native asset store: {error}", file=sys.stderr)
            return 2

    try:
        card_probe = (
            prepare_memory_card_probe(args.memory_card_source, DATA_DIR)
            if args.memory_card_source is not None
            else None
        )
    except RuntimeError as error:
        print(f"FATAL {error}", file=sys.stderr)
        return 2
    ensure_test_config(
        DATA_DIR,
        bios,
        card_probe.working.name if card_probe is not None else None,
        window=args.window,
    )
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    try:
        port, port_reservation = reserve_port(args.http_port)
    except OSError as error:
        print(f"FATAL control port {args.http_port} is unavailable: {error}", file=sys.stderr)
        return 2
    nonce = secrets.token_hex(16)
    display: VirtualDisplay | None = None
    display_name: str | None = None
    try:
        if args.window:
            display = VirtualDisplay()
            display_name = display.start()
    except (RuntimeError, OSError) as error:
        print(f"FATAL virtual display: {error}", file=sys.stderr)
        return 2
    argv = build_argv(pcsx2, DATA_DIR, LOG_DIR / "emulog.txt", chd, args.statefile, window=args.window)
    env = build_environment(
        os.environ,
        port,
        nonce,
        native_asset_root=native_asset_root,
        native_asset_manifest_sha256=native_asset_manifest_sha256,
        asset_byte_trace_mode=args.probe_asset_byte_trace,
        asset_load_timing_mode=args.probe_load_timing,
        display=display_name,
    )
    stdout = (LOG_DIR / "stdout.log").open("wb")
    try:
        port_reservation.close()
        proc = subprocess.Popen(argv, env=env, stdout=stdout, stderr=subprocess.STDOUT,
                                start_new_session=True)
    except OSError as error:
        stdout.close()
        if display is not None:
            display.stop()
        print(f"FATAL could not start control test: {error}", file=sys.stderr)
        return 2
    surface = "window" if args.window else "surfaceless"
    print(f"control-test pid={proc.pid} port={port} display={display_name or surface} audio=null", flush=True)

    def handle_signal(_signum: int, _frame: object) -> None:
        stop_process_group(proc)

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)
    deadline = time.monotonic() + args.seconds
    boot_status: dict[str, str] | None = None
    memory_card_ready_proof: dict[str, object] | None = None
    memory_card_shutdown_proof: dict[str, object] | None = None
    native_assets_proof: dict[str, object] | None = None
    native_asset_cache_proof: dict[str, object] | None = None
    native_movie_reads_proof: dict[str, object] | None = None
    native_stream_reads_proof: dict[str, object] | None = None
    native_asset_recovery_proof: dict[str, object] | None = None
    native_asset_reset_proof: dict[str, object] | None = None
    asset_byte_trace: dict[str, object] | None = None
    load_timing: dict[str, object] | None = None
    probe_error: str | None = None
    graceful_shutdown = False
    try:
        while proc.poll() is None and time.monotonic() < deadline:
            status = read_status(port)
            if status_is_verified(status, nonce, surface):
                if boot_status is None:
                    print(
                        f"control-test verified status={json.dumps(status, sort_keys=True)}",
                        flush=True,
                    )
                boot_status = status
                if card_probe is not None and args.statefile is not None:
                    try:
                        memory_card_ready_proof = await_memory_card_ready(port, deadline)
                    except (RuntimeError, ValueError, json.JSONDecodeError) as error:
                        probe_error = str(error)
                    if probe_error is not None:
                        break
                if args.probe_native_assets or args.probe_native_asset_reads:
                    try:
                        native_assets_proof = probe_native_assets(
                            port,
                            deadline,
                            args.probe_native_asset_reads,
                            LOG_DIR.parent,
                        )
                    except (RuntimeError, ValueError, json.JSONDecodeError) as error:
                        probe_error = str(error)
                if args.probe_native_asset_cache:
                    try:
                        native_asset_cache_proof = probe_native_asset_cache(
                            port, deadline, LOG_DIR.parent
                        )
                    except (RuntimeError, ValueError, json.JSONDecodeError) as error:
                        probe_error = str(error)
                if args.probe_native_movie_reads:
                    try:
                        native_movie_reads_proof = probe_native_movie_reads(
                            port, deadline, LOG_DIR.parent
                        )
                    except (RuntimeError, ValueError, json.JSONDecodeError) as error:
                        probe_error = str(error)
                if args.probe_native_stream_reads:
                    try:
                        native_stream_reads_proof = probe_native_stream_reads(
                            port, deadline, LOG_DIR.parent
                        )
                    except (RuntimeError, ValueError, json.JSONDecodeError) as error:
                        probe_error = str(error)
                if args.probe_native_ioman_state_recovery:
                    try:
                        native_asset_recovery_proof = (
                            probe_native_ioman_state_recovery(
                                port, deadline, LOG_DIR.parent
                            )
                        )
                    except (RuntimeError, ValueError, json.JSONDecodeError) as error:
                        probe_error = str(error)
                if args.probe_native_cdvd_state_recovery:
                    try:
                        native_asset_recovery_proof = (
                            probe_native_cdvd_state_recovery(
                                port, deadline, LOG_DIR.parent
                            )
                        )
                    except (RuntimeError, ValueError, json.JSONDecodeError) as error:
                        probe_error = str(error)
                if args.probe_native_asset_reset:
                    try:
                        native_asset_reset_proof = probe_native_asset_guest_reset(
                            port, deadline, LOG_DIR.parent, args.probe_native_asset_reset
                        )
                    except (RuntimeError, ValueError, json.JSONDecodeError) as error:
                        probe_error = str(error)
                if args.probe_asset_byte_trace and probe_error is None:
                    try:
                        await_native_stream_reads(
                            port,
                            deadline,
                            "native MENU01 stream reads before byte capture",
                        )
                        if args.probe_asset_byte_trace == "oracle":
                            capture_iso_oracle(port)
                        asset_byte_trace = await_asset_byte_trace(
                            port, deadline, args.probe_asset_byte_trace)
                    except (RuntimeError, ValueError, json.JSONDecodeError) as error:
                        probe_error = str(error)
                if args.probe_load_timing and probe_error is None:
                    try:
                        load_timing = await_load_timing(
                            port, deadline, args.probe_load_timing
                        )
                    except (RuntimeError, ValueError, json.JSONDecodeError) as error:
                        probe_error = str(error)
                if probe_requested and not args.hold_open:
                    break
            time.sleep(0.1)
        if proc.poll() is None and card_probe is not None:
            try:
                memory_card_shutdown_proof = drain_memory_card_writes(port)
            except RuntimeError as error:
                if probe_error is None:
                    probe_error = str(error)
        if proc.poll() is None and request_shutdown(port):
            try:
                proc.wait(timeout=10)
                graceful_shutdown = True
            except subprocess.TimeoutExpired:
                pass
    finally:
        stop_process_group(proc)
        stdout.close()
        if display is not None:
            display.stop()

    if proc.returncode != 0:
        print(f"FATAL control test exited rc={proc.returncode}; see {LOG_DIR}", file=sys.stderr)
        return 1
    if not graceful_shutdown:
        print(f"FATAL control test did not complete graceful shutdown; see {LOG_DIR}", file=sys.stderr)
        return 1
    if boot_status is None:
        print(f"FATAL {EXPECTED_SERIAL} never reached Running state; see {LOG_DIR}", file=sys.stderr)
        return 1

    card_proof: dict[str, object] | None = None
    if card_probe is not None:
        try:
            card_proof = card_probe.observe()
        except RuntimeError as error:
            print(f"FATAL {error}; see {LOG_DIR}", file=sys.stderr)
            return 1
        if args.statefile is not None:
            if memory_card_ready_proof is None:
                detail = probe_error or "readiness probe did not run"
                print(
                    f"FATAL memory-card readiness failed: {detail}; see {LOG_DIR}",
                    file=sys.stderr,
                )
                return 1
            card_proof["readiness"] = memory_card_ready_proof
        if memory_card_shutdown_proof is None:
            detail = probe_error or "shutdown readiness probe did not run"
            print(
                f"FATAL memory-card shutdown readiness failed: {detail}; see {LOG_DIR}",
                file=sys.stderr,
            )
            return 1
        card_proof["shutdown_readiness"] = memory_card_shutdown_proof
        (LOG_DIR.parent / "memory-card-proof.json").write_text(
            json.dumps(card_proof, indent=2, sort_keys=True) + "\n"
        )
        print(
            f"control-test memory-card proof={json.dumps(card_proof, sort_keys=True)}",
            flush=True,
        )

    if args.probe_native_assets or args.probe_native_asset_reads:
        if native_assets_proof is None:
            detail = probe_error or "probe did not run"
            print(
                f"FATAL native asset probe failed: {detail}; see {LOG_DIR}",
                file=sys.stderr)
            return 1
        print(
            "control-test native-assets proof="
            f"{json.dumps(native_assets_proof, sort_keys=True)}",
            flush=True)
    if args.probe_native_asset_cache:
        if native_asset_cache_proof is None:
            detail = probe_error or "probe did not run"
            print(
                f"FATAL native asset cache probe failed: {detail}; see {LOG_DIR}",
                file=sys.stderr,
            )
            return 1
        print(
            "control-test native-asset-cache proof="
            f"{json.dumps(native_asset_cache_proof, sort_keys=True)}",
            flush=True,
        )
    if args.probe_native_movie_reads:
        if native_movie_reads_proof is None:
            detail = probe_error or "probe did not run"
            print(
                f"FATAL native movie read probe failed: {detail}; see {LOG_DIR}",
                file=sys.stderr)
            return 1
        print(
            "control-test native-movie-reads proof="
            f"{json.dumps(native_movie_reads_proof, sort_keys=True)}",
            flush=True)
    if args.probe_native_stream_reads:
        if native_stream_reads_proof is None:
            detail = probe_error or "probe did not run"
            print(
                f"FATAL native stream read probe failed: {detail}; see {LOG_DIR}",
                file=sys.stderr)
            return 1
        print(
            "control-test native-stream-reads proof="
            f"{json.dumps(native_stream_reads_proof, sort_keys=True)}",
            flush=True)
    if native_recovery_requested:
        if native_asset_recovery_proof is None:
            detail = probe_error or "probe did not run"
            print(
                f"FATAL native asset state recovery probe failed: {detail}; see {LOG_DIR}",
                file=sys.stderr,
            )
            return 1
        print(
            "control-test native-asset-state-recovery proof="
            f"{json.dumps(native_asset_recovery_proof, sort_keys=True)}",
            flush=True,
        )
    if args.probe_native_asset_reset:
        if native_asset_reset_proof is None:
            detail = probe_error or "probe did not run"
            print(
                f"FATAL native {args.probe_native_asset_reset} guest reset probe failed: "
                f"{detail}; see {LOG_DIR}",
                file=sys.stderr,
            )
            return 1
        print(
            f"control-test native-{args.probe_native_asset_reset}-guest-reset proof="
            f"{json.dumps(native_asset_reset_proof, sort_keys=True)}",
            flush=True,
        )
    if args.probe_asset_byte_trace:
        if asset_byte_trace is None:
            detail = probe_error or "probe did not run"
            print(
                f"FATAL {args.probe_asset_byte_trace} asset byte trace failed: "
                f"{detail}; see {LOG_DIR}",
                file=sys.stderr)
            return 1
        output = write_asset_byte_trace(
            asset_byte_trace, args.probe_asset_byte_trace,
            args.asset_byte_trace_output, LOG_DIR.parent
        )
        print(
            f"control-test asset-byte-trace mode={args.probe_asset_byte_trace} "
            f"output={output}",
            flush=True)
    if args.probe_load_timing:
        if load_timing is None:
            detail = probe_error or "probe did not run"
            print(f"FATAL {args.probe_load_timing} load timing failed: {detail}; see {LOG_DIR}",
                  file=sys.stderr)
            return 1
        load_timing["control_status"] = boot_status
        load_timing["memory_card_proof"] = card_proof
        output = args.load_timing_output or (
            LOG_DIR.parent / f"load-timing-{args.probe_load_timing}.json")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(load_timing, indent=2, sort_keys=True) + "\n")
        print(f"control-test load-timing mode={args.probe_load_timing} output={output}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
