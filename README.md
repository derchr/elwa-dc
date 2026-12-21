# ELWA-DC Web Interface

Read out ELWA-DC using a serial port and host a web-based daemon, showing live statistics about the operation.

## Setup

Requires Python 3.10 or newer.

```bash
python3 -m venv .venv
.venv/bin/pip install -e .
```

## Running

```bash
.venv/bin/elwa-dc
```

The web interface is then served at http://localhost:3000/. The **Start**
button sends the start command to the device.

Run without hardware using `--dummy` — the daemon then serves a canned
sample status instead of querying the serial device:

```bash
.venv/bin/elwa-dc --dummy
```

## Command-line options

| Option              | Default        | Description                  |
|---------------------|----------------|------------------------------|
| `--host ADDR`       | `0.0.0.0`      | Web server bind address      |
| `--port PORT`       | `3000`         | Web server port              |
| `--serial-port DEV` | `/dev/ttyUSB0` | Serial device of the ELWA-DC |
| `--dummy`           | –              | Run without real hardware    |

`elwa-dc --help` shows the same list.

## Example screenshot

![](docs/example.png)