"""Plan the next step after a POST without blindly replaying it."""
from enum import StrEnum
from argparse import ArgumentParser


class Action(StrEnum):
    DONE = "accepted"
    RETRY = "retry after backoff"
    CHECK = "check provider records before resending"
    STOP = "stop and review"


def decide(status: int | None, attempt: int, safe_replay: bool = False) -> Action:
    """None represents a timeout. Count attempts from one, capped at three sends."""
    if attempt < 1 or (status is not None and not 100 <= status <= 599):
        raise ValueError("Use a positive attempt and a valid HTTP status")
    if status is not None and 200 <= status < 300:
        return Action.DONE
    if status not in (None, 408, 429, 500, 502, 503, 504):
        return Action.STOP
    if not safe_replay:
        return Action.CHECK
    return Action.RETRY if attempt < 3 else Action.STOP


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("result", help="HTTP status code or timeout")
    parser.add_argument("--attempt", type=int, default=1)
    parser.add_argument("--safe-replay", action="store_true")
    args = parser.parse_args()
    try:
        code = None if args.result == "timeout" else int(args.result)
        print(decide(code, args.attempt, args.safe_replay))
    except ValueError as error:
        parser.error(str(error))
