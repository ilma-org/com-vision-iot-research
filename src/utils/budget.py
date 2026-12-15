"""Disk budget guards.

Call `check_budget()` before writing large outputs. It raises `DiskBudgetError`
when a folder is over its budget or when free disk space is below the floor.

Run `python -m src.utils.budget` from the repo root to print a report.
"""
import shutil
from pathlib import Path

GB = 1024**3
REPO = Path(__file__).resolve().parents[2]

# Free space that must stay on the disk (the dev machine has little).
MIN_FREE_GB = 2.0

# Max size per top-level folder, in GB.
BUDGETS_GB = {
    ".venv": 1.5,
    "data": 0.5,
    "models": 0.3,
    "experiments": 0.1,
}


class DiskBudgetError(RuntimeError):
    pass


def dir_size(path) -> int:
    """Total size in bytes of regular files under path. Symlinks are skipped."""
    path = Path(path)
    if not path.exists():
        return 0
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file() and not f.is_symlink())


def free_bytes(path=REPO) -> int:
    return shutil.disk_usage(path).free


def check_budget(folder: str, extra_bytes: int = 0, repo=REPO) -> None:
    """Raise DiskBudgetError if writing `extra_bytes` to `folder` breaks a limit.

    `folder` is a top-level name in BUDGETS_GB, for example "data".
    """
    limit = BUDGETS_GB[folder] * GB
    used = dir_size(Path(repo) / folder)
    if used + extra_bytes > limit:
        raise DiskBudgetError(
            f"{folder}/ would reach {(used + extra_bytes) / GB:.2f} GB, budget is {BUDGETS_GB[folder]:.2f} GB"
        )
    free = free_bytes(repo)
    if free - extra_bytes < MIN_FREE_GB * GB:
        raise DiskBudgetError(
            f"free disk would drop to {(free - extra_bytes) / GB:.2f} GB, floor is {MIN_FREE_GB:.2f} GB"
        )


def report(repo=REPO) -> str:
    lines = [f"{'folder':<12}{'used GB':>9}{'budget GB':>11}  status"]
    for name, limit in BUDGETS_GB.items():
        used = dir_size(Path(repo) / name) / GB
        lines.append(f"{name:<12}{used:>9.2f}{limit:>11.2f}  {'OVER' if used > limit else 'ok'}")
    free = free_bytes(repo) / GB
    lines.append(f"{'disk free':<12}{free:>9.2f}{MIN_FREE_GB:>11.2f}  {'LOW' if free < MIN_FREE_GB else 'ok'}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report())
