"""Run the clang-tidy hook of two commits on real compile_commands.json files."""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

WORK = os.path.abspath(sys.argv[1])
HOOKS = dict(arg.split("=", 1) for arg in sys.argv[2:])
CHECKS = "--checks=-*,clang-diagnostic-*,bugprone-assert-side-effect"
SCAN = ["-DCMAKE_CXX_STANDARD=20", "-DCMAKE_CXX_SCAN_FOR_MODULES=ON"]
WINDOWS = os.name == "nt"


def sh(cmd, cwd=None, **kw):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, encoding="utf-8", errors="replace", **kw)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def configure(folder, *args):
    shutil.rmtree(os.path.join(folder, "build"), ignore_errors=True)
    r = sh(["cmake", "-S", ".", "-B", "build", "-G", "Ninja", "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON", *args], folder)
    if r.returncode:
        print("  CONFIGURE FAILED", (r.stdout + r.stderr)[-1500:])
        return []
    with open(os.path.join(folder, "build", "compile_commands.json"), encoding="utf-8") as f:
        entries = json.load(f)
    paths = [os.path.normpath(os.path.join(e["directory"], e["file"])) for e in entries]
    mine = [(p, e) for p, e in zip(paths, entries) if p.startswith(os.path.normpath(folder) + os.sep)]
    print("  entries:", len(entries), "sample:", mine[-1][1]["command"][:1100])
    files = dict.fromkeys(os.path.relpath(p, folder) for p, _ in mine)
    return [f for f in files if not f.startswith(("build", ".."))]


def hook(name, folder, files, *extra, env=None):
    start = time.time()
    r = sh([HOOKS[name], "--version=23.1.6", "--all-lines", *extra, CHECKS, *files], folder, env=env)
    out = r.stdout + r.stderr
    command = Counter(re.sub(r"[^\s']*\.(modmap|ifc|pch|obj)\b", r"X.\1", line) for line in out.splitlines() if re.match(r"(error|warning):", line))
    code = Counter(m.group(1) for m in re.finditer(r"^\S.*?:\d+:\d+: ((?:error|warning): .*)", out, re.M))
    print(f"  {name:4} rc={r.returncode} files={len(files)} about-the-command={sum(command.values())} in-code={sum(code.values())} {time.time() - start:.1f}s")
    for line, n in command.most_common(8):
        print(f"       {n:4} x {line[:230]}")
    for line, n in code.most_common(5):
        print(f"       {n:4} x [code] {line[:200]}")
    if r.returncode and not command and not code:
        print("       OUTPUT:", out[-800:])
    return r.returncode


def both(title, folder, files, *extra, env=None):
    print(f"\n## {title}", flush=True)
    if files:
        for name in HOOKS:
            hook(name, folder, files, *extra, env=env)
    sys.stdout.flush()


def clone(repo):
    folder = os.path.join(WORK, repo.split("/")[1])
    r = sh(["git", "clone", "-q", "--depth", "1", f"https://github.com/{repo}", folder])
    if r.returncode:
        print(r.stderr)
    return folder


def main():
    os.makedirs(WORK, exist_ok=True)
    for tool in (["cl"], ["cmake", "--version"], ["ninja", "--version"], ["clang-cl", "--version"]):
        if shutil.which(tool[0]):
            r = sh(tool)
            print(tool[0], (r.stdout + r.stderr).strip().splitlines()[0])
    print(os.environ.get("VCToolsVersion"), sys.version.split()[0])

    small = os.path.join(WORK, "small")
    os.makedirs(small)
    sh(["git", "init", "-q"], small)
    write(f"{small}/CMakeLists.txt", """cmake_minimum_required(VERSION 3.28)
project(a CXX)
set(CMAKE_CXX_STANDARD 20)
add_library(a main.cpp)
target_precompile_headers(a PRIVATE <vector> <string>)
if(MSVC)
  target_compile_options(a PRIVATE /W4 /WX /MP /permissive- /utf-8 /sdl /Zc:__cplusplus /Zc:preprocessor /external:W0)
endif()
""")
    write(f"{small}/main.cpp", "#include <string>\n#include <vector>\nint size(const std::vector<std::string> &v) { return static_cast<int>(v.size()); }\n")
    files = configure(small)
    both("small C++20 + PCH, before a build", small, files)
    r = sh(["cmake", "--build", "build"], small)
    print("  build:", r.returncode, r.stdout[-300:] if r.returncode else "")
    for root, _, names in os.walk(f"{small}/build"):
        for n in names:
            if n.endswith(".modmap"):
                print("  ", n, open(os.path.join(root, n), encoding="utf-8").read()[:300])
    both("the same after a build", small, files)
    if WINDOWS:
        plain = {k: v for k, v in os.environ.items() if k.upper() not in {"INCLUDE", "LIB", "LIBPATH", "VCINSTALLDIR", "VCTOOLSINSTALLDIR", "VSINSTALLDIR", "WINDOWSSDKDIR", "WINDOWSSDKVERSION"}}
        both("the same, outside a Visual Studio prompt", small, files, env=plain)
    else:
        plain = None
    if WINDOWS:
        analyze = configure(small, "-DCMAKE_CXX_FLAGS=/EHsc /analyze /analyze:external-")
        both("with /analyze", small, analyze)
        configure(small)
        sh(["cmake", "--build", "build"], small)
        both("built again", small, files)
    r = sh(["cmake", "--build", "build", "--target", "clean"], small)
    both("the same after a clean", small, files)

    print("\n## 12 hook processes at once, 15 rounds, no copy yet")
    bad = Counter()
    for _ in range(15):
        shutil.rmtree(f"{small}/.git/cpp-linter-hooks", ignore_errors=True)
        with ThreadPoolExecutor(12) as pool:
            for r in pool.map(lambda _: sh([HOOKS["fix"], "--version=23.1.6", "--all-lines", CHECKS, *files], small), range(12)):
                bad[(r.returncode, (r.stdout + r.stderr)[:200])] += 1
    for (rc, text), n in bad.most_common():
        print(f"  {n} x rc={rc} {text!r}")
    sys.stdout.flush()

    projects = {
        "fmtlib/fmt": [*SCAN, "-DFMT_PEDANTIC=ON", "-DFMT_WERROR=ON"],
        "gabime/spdlog": [*SCAN, "-DSPDLOG_BUILD_WARNINGS=ON", "-DSPDLOG_ENABLE_PCH=ON"],
        "jbeder/yaml-cpp": ["-DYAML_CPP_BUILD_TESTS=OFF"],
        "google/benchmark": ["-DBENCHMARK_ENABLE_TESTING=OFF"],
        "catchorg/Catch2": [*SCAN, "-DCATCH_DEVELOPMENT_BUILD=ON"],
    }
    with ThreadPoolExecutor(5) as pool:
        folders = list(pool.map(clone, projects))
    for (repo, args), folder in zip(projects.items(), folders):
        print(f"\n# {repo}")
        files = configure(folder, *args)
        both(repo, folder, files[:40], "--jobs=4")
    if WINDOWS and shutil.which("clang-cl"):
        print("\n# fmt with clang-cl")
        files = configure(folders[0], "-DCMAKE_CXX_COMPILER=clang-cl", *projects["fmtlib/fmt"])
        both("fmt with clang-cl", folders[0], files[:15], "--jobs=4")


main()
