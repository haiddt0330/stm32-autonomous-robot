"""Shared, hardware-free C++ toolchain support for tests and diagrams."""

import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def find_gpp():
    """Respect CXX, then PATH, then the WinGet WinLibs installation."""
    configured = os.environ.get("CXX")
    found = shutil.which(configured or "g++")
    if found:
        return Path(found)
    if configured:
        return None
    if os.name == "nt":
        packages = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/WinGet/Packages"
        matches = sorted(packages.glob("BrechtSanders.WinLibs.POSIX.UCRT_*/mingw64/bin/g++.exe"))
        if matches:
            return matches[-1]
    return None


def compiler_environment(compiler):
    env = os.environ.copy()
    env["PATH"] = str(compiler.parent) + os.pathsep + env.get("PATH", "")
    # A developer's shell must not silently change the simulated wheel model.
    env.pop("SIM_LAG", None)
    env.pop("SIM_DIFF_GAIN", None)
    return env


def run(command, cwd=ROOT, env=None, timeout=120):
    try:
        result = subprocess.run(
            [str(arg) for arg in command], cwd=cwd, env=env, timeout=timeout,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        output = "\n".join(part.rstrip() for part in (result.stdout, result.stderr) if part.strip())
        return result.returncode, output
    except subprocess.TimeoutExpired as exc:
        parts = [part for part in (exc.stdout, exc.stderr) if part]
        output = "\n".join(part.decode("utf-8", "replace") if isinstance(part, bytes)
                           else part for part in parts)
        return -1, f"{output}\nTimed out after {timeout} seconds"
    except OSError as exc:
        return -1, str(exc)


def compile_host(compiler, source, executable, flags=(), env=None):
    return run(
        [compiler, "-std=c++17", "-O2", "-Wall", *flags, source, "-o", executable],
        env=env, timeout=300,
    )
