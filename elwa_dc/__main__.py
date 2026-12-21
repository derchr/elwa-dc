"""Entry point for ``python -m elwa_dc`` and the ``elwa-dc`` console script."""

import argparse
import logging

import uvicorn

from .device import DEFAULT_SERIAL_PORT
from .server import POLL_INTERVAL_SECS, create_app


def main():
    parser = argparse.ArgumentParser(
        prog="elwa-dc",
        description="ELWA-DC web interface and status daemon.",
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        metavar="ADDR",
        help="web server bind address (default: %(default)s)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=3000,
        metavar="PORT",
        help="web server port (default: %(default)s)",
    )
    parser.add_argument(
        "--serial-port",
        default=DEFAULT_SERIAL_PORT,
        metavar="DEV",
        help="serial device of the ELWA-DC (default: %(default)s)",
    )
    parser.add_argument(
        "--poll-interval",
        type=int,
        default=POLL_INTERVAL_SECS,
        metavar="SECS",
        help="seconds between device polls that refresh the cache (default: %(default)s)",
    )
    parser.add_argument(
        "--dummy",
        action="store_true",
        help="run without real hardware (serve a canned sample status)",
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    app = create_app(
        serial_port=args.serial_port,
        dummy=args.dummy,
        poll_interval_secs=args.poll_interval,
    )
    print(f"Open the Web Interface with this URL: http://localhost:{args.port}/")
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()