"""Environment loading.

Keys live outside the repos, in one local folder that is never committed or synced:

    C:/repos/.secrets/common.env     keys every repo uses (Polygon, Schwab app, DATA_ROOT, ...)
    C:/repos/.secrets/<repo>.env     keys one repo uses

load_env() reads common.env, then <repo>.env, then a local <cwd>/.env (CI writes one);
later files override earlier ones, and files override the process environment.
The .secrets folder is found via SECRETS_DIR, else by walking up from the working directory.
"""
import os
from pathlib import Path
from typing import Optional


def _parse_env_file(path: Path) -> dict:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def secrets_dir() -> Optional[Path]:
    explicit = os.getenv("SECRETS_DIR")
    if explicit:
        return Path(explicit)
    here = Path.cwd().resolve()
    for d in (here, *here.parents):
        cand = d / ".secrets"
        if cand.is_dir():
            return cand
    return None


def _repo_name() -> str:
    """Name of the repo we're running in: the nearest parent of cwd holding .git."""
    here = Path.cwd().resolve()
    for d in (here, *here.parents):
        if (d / ".git").exists():
            return d.name
    return here.name


def env_files() -> list:
    """The env files load_env() reads, in order (only those that exist)."""
    files = []
    sd = secrets_dir()
    if sd:
        files += [sd / "common.env", sd / f"{_repo_name()}.env"]
    files.append(Path.cwd() / ".env")
    return [f for f in files if f.exists()]


def load_env():
    for f in env_files():
        for k, v in _parse_env_file(f).items():
            os.environ[k] = v


def write_env_key(key: str, value: str) -> Path:
    """Persist key=value in the file it came from (the last file defining it), else the
    repo's secrets file, else <cwd>/.env. Returns the file written."""
    target = None
    for f in env_files():
        if key in _parse_env_file(f):
            target = f
    if target is None:
        sd = secrets_dir()
        target = (sd / f"{_repo_name()}.env") if sd else (Path.cwd() / ".env")

    if not target.exists():
        target.write_text(f"{key}={value}\n", encoding="utf-8")
        return target
    lines = target.read_text(encoding="utf-8").splitlines(keepends=True)
    found = False
    new_lines = []
    for line in lines:
        if line.strip().startswith(f"{key}="):
            new_lines.append(f"{key}={value}\n")
            found = True
        else:
            new_lines.append(line if line.endswith("\n") else line + "\n")
    if not found:
        new_lines.append(f"{key}={value}\n")
    target.write_text("".join(new_lines), encoding="utf-8")
    return target


def getenv_required(key: str) -> str:
    val = os.getenv(key)
    if not val:
        raise RuntimeError(f"Missing required env var: {key}")
    return val
