"""Exercise two actual checkpoint readers. Both play binaries need the ExchangeRound.inl test."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def run(previous, current, maps):
    repo = Path(__file__).resolve().parents[1]
    for endless in (False, True):
        for first, second in ((previous, current), (current, previous)):
            with tempfile.TemporaryDirectory(prefix="round-exchange-") as directory:
                env = dict(os.environ, HARNESS_EXCHANGE_TEMP=directory)
                env.pop("HARNESS_EXCHANGE_ENDLESS", None)
                if endless:
                    env["HARNESS_EXCHANGE_ENDLESS"] = "1"
                for binary, action in ((first, "write"), (second, "rewrite"), (first, "read")):
                    env["HARNESS_EXCHANGE_STEP"] = action
                    result = subprocess.run([binary, "saves", repo, maps, "--case=exchange_round"],
                                            env=env, text=True, stdout=subprocess.PIPE)
                    # Older harnesses can return success when no case matched.
                    if result.returncode or "PASS  exchange_round" not in result.stdout:
                        print(result.stdout)
                        raise RuntimeError(f"{binary} did not run the exchange case")
            print("PASS", "endless" if endless else "normal", first, "via", second, "and back")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: exchange_round.py previous-play current-play maps")
    run(*sys.argv[1:])
