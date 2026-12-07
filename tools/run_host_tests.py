#!/usr/bin/env python3
"""Run firmware simulations and telemetry checks without connecting to hardware."""

import argparse
from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import sys
import tempfile

from host_tools import compiler_environment, compile_host, find_gpp, run


SCENARIOS = """commands obstacle-map clearance route wrap random14 random15 random16
random17 block block-center late range-stale manual stall-left stall-right wrong-dir
mpu-read mpu-stale mpu-invalid timeout mpu-frozen encoder-jump miss goal coast
init-bias init-systick uart place drift drift-nofix motor motor-nosync
map range-ofs range-ofs-raw floor floor-late floor-off auto-start early-press stall-ignored stuck-257
stiction goal-first-phantom goal-first-stale goal-first-miss floor-load
goal-first-hit-bump goal-first-hit-push goal-first-hit-near""".split()
NOLOCK_SCENARIOS = "no-lock-gyro no-lock-wheel no-lock-encoder recover-side recover-heading recover-uturn".split()
PLANTS = (
    ("ideal", {"SIM_LAG": "0.12", "SIM_DIFF_GAIN": "1.0"}),
    ("measured-response", {"SIM_LAG": "0.22", "SIM_DIFF_GAIN": "0.55"}),
    ("charged-battery", {"SIM_LAG": "0.22", "SIM_DIFF_GAIN": "0.85"}),
)
HOLD_FLAGS = ("-DNO_STOP=0", "-DZONE_A_REACTIVE=0", "-DNUDGE_ENABLE=0")


@dataclass(frozen=True)
class Program:
    name: str
    source: str
    flags: tuple = ()
    marker: str = "ALL PASS"
    arguments: tuple = ()
    plants: tuple = (("default", {}),)


def navigation_program(version, kind, flags=(), **options):
    source_version = "v4" if version == "v4_tich_hop_ne" else version
    source = f"test/ne_vat_can_{source_version}_{kind}.cpp"
    includes = (f"-Isrc/ne_vat_can_{version}", "-Iinclude", "-Itest")
    return Program(f"{version}-{kind}", source, includes + tuple(flags), **options)


def programs(suite):
    """Keep build variants as data; the same runner handles each version."""
    if suite in ("all", "core"):
        yield Program("tof-filter", "test/tof_filter_host.cpp", ("-Isrc",), "PASS")
    if suite in ("all", "legacy"):
        yield Program("v1", "test/ne_vat_can_host.cpp", ("-Isrc",))
        yield navigation_program("v2", "host", ("-DGEOM_MEASURED=1",))
        for version in ("v3", "v4", "v4_tich_hop_ne"):
            yield navigation_program(version, "host", ("-DGEOM_MEASURED=1",))
            for loc in (0, 1):
                yield navigation_program(version, "detour", ("-DGEOM_MEASURED=1", f"-DLOC_ENABLE={loc}"))
    if suite in ("all", "v5"):
        yield navigation_program("v5", "host", ("-DGEOM_MEASURED=1", *HOLD_FLAGS), plants=PLANTS)
        for kind in ("detour", "nostop"):
            for loc in (0, 1):
                yield navigation_program("v5", kind, ("-DGEOM_MEASURED=1", f"-DLOC_ENABLE={loc}"), plants=PLANTS)
    if suite in ("all", "pairs"):
        for geometry in (0, 1):
            for loc in (0, 1):
                yield navigation_program(
                    "v5", "detour", (f"-DGEOM_MEASURED={geometry}", f"-DLOC_ENABLE={loc}"),
                    marker="PASS", arguments=("--pairs",), plants=PLANTS,
                )


class Runner:
    def __init__(self, compiler, work, log_dir):
        self.compiler = compiler
        self.env = compiler_environment(compiler)
        self.work = work
        self.log_dir = log_dir
        self.failures = 0
        self.checks = 0
        self.builds = 0

    def record(self, name, code, output, marker=""):
        self.checks += 1
        ok = code == 0 and (not marker or any(marker in line for line in output.splitlines()))
        if self.log_dir:
            (self.log_dir / f"{self.checks:03d}.txt").write_text(f"{name}\n{output}\n", encoding="utf-8")
        print(f"{'PASS' if ok else 'FAIL'} {name}", flush=True)
        if not ok:
            self.failures += 1
            print("\n".join("  " + line for line in output.splitlines()[-8:]), flush=True)
        return ok

    def build(self, program):
        self.builds += 1
        executable = self.work / f"host_{self.builds}{'.exe' if os.name == 'nt' else ''}"
        code, output = compile_host(self.compiler, program.source, executable, program.flags, self.env)
        if code or "warning:" in output.lower():
            self.record(f"build {program.name}", code or 1, output)
            return None
        return executable

    def program(self, program):
        executable = self.build(program)
        if executable:
            variant = " ".join(flag for flag in program.flags if flag.startswith("-D"))
            for model, variables in program.plants:
                code, output = run([executable, *program.arguments], env={**self.env, **variables}, timeout=300)
                self.record(f"{program.name} [{model}] {variant}", code, output, program.marker)

    def static_route(self, cps_values):
        for cps in cps_values:
            for no_lock in (False, True):
                flags = ("-Iinclude", "-Isrc", f"-DSTATIC_ROUTE_CRUISE_CPS={cps}.0f")
                if no_lock:
                    flags += ("-DSTATIC_ROUTE_NO_STOP", "-DSTATIC_ROUTE_GOAL_FIRST=1")
                name = f"static-route-{cps}" + ("-no-lock" if no_lock else "")
                executable = self.build(Program(name, "test/static_route_host.cpp", flags))
                if not executable:
                    continue
                for scenario in NOLOCK_SCENARIOS if no_lock else SCENARIOS:
                    command = [executable, scenario]
                    if self.log_dir and scenario in ("route", "block", "random15"):
                        command.append(self.log_dir / f"sim_{cps}_{scenario}.csv")
                    code, output = run(command, env=self.env)
                    self.record(f"{name}/{scenario}", code, output, "PASS")

    def web(self):
        node = shutil.which("node")
        fallback = Path("C:/Program Files/nodejs/node.exe")
        if not node and fallback.is_file():
            node = str(fallback)
        if not node:
            self.record("web dependencies", 1, "Node.js is required. Install it or explicitly use --no-web.")
            return
        code, output = run([node, "tools/web/check_sim.js"], env=self.env)
        self.record("web simulator", code, output, "all checks passed")
        executable = self.build(Program("telemetry", "test/ut_host.cpp", ("-Itest/stub", "-Isrc", '-DUT_ENV="host"')))
        if executable:
            code, output = run([executable], env=self.env)
            if code:
                self.record("telemetry producer", code, output)
                return
            frames = self.work / "telemetry.txt"
            frames.write_text(output + "\n", encoding="utf-8")
            code, output = run([node, "tools/web/test_ut_protocol.js", frames], env=self.env)
            self.record("C++ telemetry -> JavaScript parser", code, output, "PASS")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("all", "core", "v5", "pairs", "legacy", "web"), default="all")
    parser.add_argument("--cps", type=int, choices=(400, 700), help="Static-route speed (default: both)")
    parser.add_argument("--log", type=Path, metavar="DIR", help="Save complete check output and route CSVs")
    parser.add_argument("--no-web", action="store_true", help="Skip web checks in the full suite")
    args = parser.parse_args()
    if args.no_web and args.suite == "web":
        parser.error("--suite web cannot be combined with --no-web")
    compiler = find_gpp()
    if not compiler:
        print("C++ compiler not found. Install g++ or set CXX to its executable path.")
        return 2
    if args.log:
        args.log.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="robot_tests_") as temp:
        runner = Runner(compiler, Path(temp), args.log)
        if args.suite in ("all", "legacy"):
            runner.static_route((args.cps,) if args.cps else (400, 700))
        for program in programs(args.suite):
            runner.program(program)
        if args.suite == "web" or (args.suite == "all" and not args.no_web):
            runner.web()
        print(f"Result: {runner.checks - runner.failures}/{runner.checks} checks passed; {runner.failures} failed.")
        return 1 if runner.failures else 0


if __name__ == "__main__":
    sys.exit(main())
