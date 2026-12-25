"""Share the machine with the editor and other tools."""
import os


def default_workers(variable="WORKERS"):
    try:
        requested = int(os.getenv(variable, "0"))
    except ValueError:
        requested = 0
    if requested > 0:
        return requested
    if os.getenv("CI", "").lower() in ("1", "true", "yes", "on"):
        return os.cpu_count() or 4
    return max(1, min(4, (os.cpu_count() or 2) // 2))
