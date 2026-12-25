#!/usr/bin/python3
"""A desktop's portal on a bus of its own, for tests of the setup window: it says what it was asked and answers for the player.

    /usr/bin/python3 tools/stand_in_portal.py <answer> <log> -- <command>...

Started by `tools/play_product.py --portal <answer>`, inside its hidden screen. The bus starts no other program, so no
request reaches the user's own desktop. Answers:

    <a file>    chosen after three seconds, in which a window lies over the program, as a system's would
    dismiss     the same, and closed without a choice
    refuse      the portal is there and refuses to open a window
    none        the portal is there without a file window

It needs the system's Python with PyGObject and GTK 3.
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BUS = """<!DOCTYPE busconfig PUBLIC "-//freedesktop//DTD D-Bus Bus Configuration 1.0//EN" "http://www.freedesktop.org/standards/dbus/1.0/busconfig.dtd">
<busconfig><type>session</type><listen>unix:dir={folder}</listen><auth>EXTERNAL</auth>
<policy context="default"><allow send_destination="*"/><allow eavesdrop="true"/><allow own="*"/></policy></busconfig>
"""
CHOOSER = """<interface name="org.freedesktop.portal.FileChooser"><property name="version" type="u" access="read"/>
<method name="OpenFile"><arg type="s" direction="in"/><arg type="s" direction="in"/><arg type="a{sv}" direction="in"/>
<arg type="o" direction="out"/></method></interface>"""
SETTINGS = """<interface name="org.freedesktop.portal.Settings"><property name="version" type="u" access="read"/></interface>"""
DESKTOP = "/org/freedesktop/portal/desktop"
SECONDS = 3


def serve(answer: str, log: Path) -> None:
    import gi

    gi.require_version("Gtk", "3.0")
    from gi.repository import Gio, GLib, Gtk

    def note(text: str) -> None:
        with log.open("a") as file:
            file.write(text + "\n")

    def called(bus, _sender, _path, _interface, _method, parameters, invocation) -> None:
        _, title, options = parameters.unpack()
        note(f"asked: {title}, filters {[name for name, _ in options.get('filters', [])]}")
        if answer == "refuse":
            invocation.return_dbus_error("org.freedesktop.portal.Error.Failed", "refused")
            return
        request = f"{DESKTOP}/request/test"
        invocation.return_value(GLib.Variant("(o)", (request,)))
        window = Gtk.Window(title="Stand-in for the system's file window")
        window.set_default_size(700, 400)
        window.show_all()

        def finish() -> bool:
            window.destroy()
            result = (1, {}) if answer == "dismiss" else (0, {"uris": GLib.Variant("as", [Path(answer).resolve().as_uri()])})
            bus.emit_signal(None, request, "org.freedesktop.portal.Request", "Response", GLib.Variant("(ua{sv})", result))
            note("answered: " + answer)
            return False

        GLib.timeout_add_seconds(SECONDS, finish)

    def acquired(bus, _name) -> None:
        interfaces = SETTINGS if answer == "none" else SETTINGS + CHOOSER
        for interface in Gio.DBusNodeInfo.new_for_xml(f"<node>{interfaces}</node>").interfaces:
            bus.register_object(DESKTOP, interface, called, lambda *_: GLib.Variant("u", 4), None)

    Gio.bus_own_name(Gio.BusType.SESSION, "org.freedesktop.portal.Desktop", Gio.BusNameOwnerFlags.NONE, acquired,
                     lambda *_: note("ready"), lambda *_: note("no name on the bus"))
    GLib.MainLoop().run()


def main() -> int:
    if sys.argv[1] == "--serve":
        serve(sys.argv[2], Path(sys.argv[3]))
        return 0
    answer, log, command = sys.argv[1], Path(sys.argv[2]), sys.argv[4:]
    log.write_text("")
    with tempfile.TemporaryDirectory() as folder:
        config = Path(folder) / "bus.conf"
        config.write_text(BUS.format(folder=folder))
        with subprocess.Popen(["dbus-daemon", f"--config-file={config}", "--nofork", "--print-address"], stdout=subprocess.PIPE, text=True) as bus:
            environment = {**os.environ, "DBUS_SESSION_BUS_ADDRESS": bus.stdout.readline().strip()}
            portal = subprocess.Popen([sys.executable, __file__, "--serve", answer, str(log)],
                                      env={**environment, "GDK_BACKEND": "x11", "GTK_USE_PORTAL": "0", "NO_AT_BRIDGE": "1"})
            while "ready" not in log.read_text() and portal.poll() is None:
                time.sleep(0.05)  # the program asks for it once, at its start
            product = subprocess.Popen(command, env=environment)
            signal.signal(signal.SIGTERM, lambda *_: product.terminate())
            try:
                return product.wait()
            finally:
                portal.terminate()
                portal.wait()
                bus.terminate()


if __name__ == "__main__":
    sys.exit(main())
