#!/usr/bin/env python3
"""
Early tray helper for the Unified Tray applet.

Cinnamon loads panel applets after the session has started. Programs that start
at login can look for a tray before the applet exists; they then fall back to an
older tray method (XEmbed) or report that AppIndicator support is missing.
This process is started at login by an autostart entry that the applet writes.
It creates the same kind of XApp status-icon monitor as the applet, which makes
xapp-sn-watcher publish org.kde.StatusNotifierWatcher right away, so those
programs find a tray host.

It exits as soon as the applet starts its own monitor.
"""
import sys
import time

try:
    import gi
    gi.require_version("Gio", "2.0")
    gi.require_version("GLib", "2.0")
    gi.require_version("XApp", "1.0")
    from gi.repository import Gio, GLib, XApp
except Exception:
    sys.exit(0)

MONITOR_PREFIX = "org.x.StatusIconMonitor."


def get_bus():
    # The bus may not be ready yet in an early session-start phase: retry briefly
    for _ in range(80):
        try:
            return Gio.bus_get_sync(Gio.BusType.SESSION, None)
        except GLib.Error:
            time.sleep(0.25)
    return None


def list_monitors(conn):
    try:
        result = conn.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus",
                                "org.freedesktop.DBus", "ListNames", None,
                                GLib.VariantType.new("(as)"), Gio.DBusCallFlags.NONE,
                                2000, None)
        return [name for name in result.unpack()[0] if name.startswith(MONITOR_PREFIX)]
    except Exception:
        return []


def main():
    conn = get_bus()
    if conn is None:
        return 0

    # A monitor is already there (the applet, or the stock applet): nothing to do
    if list_monitors(conn):
        return 0

    loop = GLib.MainLoop()
    state = {"own": None}

    def on_name_owner_changed(c, sender, path, iface, signal, params):
        try:
            name, old_owner, new_owner = params.unpack()
        except Exception:
            return
        if state["own"] and new_owner and name.startswith(MONITOR_PREFIX) and name != state["own"]:
            loop.quit()   # the applet's real monitor is here

    # Match the namespace without its dot: the bus matches the name itself and names that
    # start with it plus a dot.
    conn.signal_subscribe("org.freedesktop.DBus", "org.freedesktop.DBus", "NameOwnerChanged",
                          "/org/freedesktop/DBus", MONITOR_PREFIX.rstrip("."),
                          Gio.DBusSignalFlags.MATCH_ARG0_NAMESPACE, on_name_owner_changed)

    # This owns a monitor name and starts xapp-sn-watcher (it does not show icons itself)
    monitor = XApp.StatusIconMonitor()

    tries = [0]

    def check():
        names = list_monitors(conn)
        if state["own"] is None:
            if names:
                state["own"] = names[0]
                if any(name != state["own"] for name in names):
                    loop.quit()
                    return False
                return True
            tries[0] += 1
            if tries[0] > 100:     # no monitor name after 10 s: stop instead of running forever
                loop.quit()
                return False
            return True
        if any(name != state["own"] for name in names):
            loop.quit()
            return False
        return True

    GLib.timeout_add(100, check)

    try:
        loop.run()
    except KeyboardInterrupt:
        pass
    # keep the monitor alive until the loop ends
    del monitor
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
