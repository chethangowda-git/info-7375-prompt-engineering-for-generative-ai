"""REGISTER.md "Owners": Chethan pauses the agent by creating a file named PAUSE in this folder.

While it exists, the run, the gate check, the evaluation and the demos refuse to start: no
network, no files written. Recording an approval or refusal (gate.approve) is Chethan's own act
and still works. To resume, Chethan moves the PAUSE file away.
"""

from pathlib import Path

from agent import policy

PAUSE_NAME = "PAUSE"


def pause_file():
    return Path(policy.ROOT) / PAUSE_NAME


def refuse_if_paused(what):
    """Return a message (and print it) if paused, else None."""
    f = pause_file()
    if f.exists():
        msg = f"PAUSED: {f} exists, so {what} refuses to run. Chethan moves the file away to resume."
        print(msg)
        return msg
    return None
