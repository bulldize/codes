from pathlib import Path
import os
import sys

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from simulation_loop_detector.visualization import create_dash_app


def _resolve_runtime_config() -> tuple[str, int, bool]:
    host = os.getenv("LOOP_DETECTOR_HOST", "0.0.0.0")

    port_raw = os.getenv("LOOP_DETECTOR_PORT", "8050")
    try:
        port = int(port_raw)
    except ValueError:
        port = 8050

    debug_raw = os.getenv("LOOP_DETECTOR_DEBUG", "1").strip().lower()
    debug = debug_raw not in {"0", "false", "no"}
    return host, port, debug


def main() -> None:
    host, port, debug = _resolve_runtime_config()
    app = create_dash_app()
    app.run(debug=debug, host=host, port=port)


if __name__ == "__main__":
    main()
