"""The composition root of the MiraBox Stream Dock plugin: wires the adapters into the application.

Stream Dock starts the plugin as:

    xbox-elite-controller.exe -port <port> -pluginUUID <uuid> -registerEvent <event> -info <json>

Test and development switches: ELITE_CONTROLLER_SIMULATOR (invented controllers, see adapters/controllers/simulator.py)
and PLUGIN_LOG_DIR.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
from collections.abc import Mapping, Sequence
from time import sleep  # a name of this module: tests replace it here, not in the shared time module

from .adapters.controllers.macos import MacControllers
from .adapters.controllers.simulator import SimulatedControllers
from .adapters.controllers.unsupported import NoControllers
from .adapters.controllers.windows import WindowsControllers
from .adapters.streamdock.actions import Services, action_factory
from .adapters.streamdock.runtime import Logger, Plugin, log, setup_logging
from .application.monitor import Monitor
from .application.ports import ControllerSource, Log

SIMULATOR_ENV = "ELITE_CONTROLLER_SIMULATOR"


def local_now() -> dt.datetime:
    return dt.datetime.now().astimezone()


def choose_source(environ: Mapping[str, str], system: str, logger: Log) -> ControllerSource:
    if script := environ.get(SIMULATOR_ENV):
        logger.info("controllers: the simulator (invented)")
        return SimulatedControllers(script)
    if system == "win32":
        return WindowsControllers()
    if system == "darwin":
        return MacControllers()
    return NoControllers(system, logger)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Xbox Elite Controller plugin (Stream Dock starts it)")
    parser.add_argument("-port", type=int, required=True, help="Stream Dock's WebSocket port")
    parser.add_argument("-pluginUUID", required=True, help="the plugin's id for this session")
    parser.add_argument("-registerEvent", required=True, help="the event that registers the plugin")
    parser.add_argument("-info", required=True, help="Stream Dock and device information (JSON)")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, startup_delay: float = 1.0) -> None:
    setup_logging()
    try:
        args = parse_args(argv)
    except SystemExit:
        # A windowed executable has no console for argparse's message: leave one in logs/plugin.log.
        log.error("started without Stream Dock's arguments; Stream Dock starts this program, it is not run by hand")
        raise
    log.info("plugin start")
    sleep(startup_delay)  # as the SDK does: give Stream Dock a moment before connecting
    monitor = Monitor(choose_source(os.environ, sys.platform, Logger()), Logger())
    create = action_factory(Services(monitor, local_now))
    plugin = Plugin(args.port, args.pluginUUID, args.registerEvent, create, on_wake=monitor.read_now)
    monitor.start()
    plugin.start()
    plugin.stopped.wait()
    monitor.stop()
    log.info("plugin stopped")
