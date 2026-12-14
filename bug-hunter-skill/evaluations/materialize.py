"""Create a blind fixture without executing repository code or exposing its rubric."""
import argparse
import json
import shutil
from pathlib import Path, PurePosixPath, PureWindowsPath


def load_cases(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Expected list of cases")
    result = {}
    for case in data:
        key = case["id"]
        if not isinstance(key, str) or not key or key in result:
            raise ValueError(f"Missing or duplicate case ID: {key}")
        result[key] = case
    return result


def materialize(case, destination):
    paths = case["files"]
    if not isinstance(paths, dict) or not paths:
        raise ValueError("Fixture must contain files")
    safe = {}
    for raw, content in paths.items():
        p = PurePosixPath(raw)
        if (not raw or p.is_absolute() or PureWindowsPath(raw).drive
                or "\\" in raw or any(part in ("", ".", "..") for part in raw.split("/"))
                or any(part.lower() == ".git" for part in p.parts)
                or not isinstance(content, str)):
            raise ValueError(f"Unsafe fixture entry: {raw}")
        key = raw.casefold()
        if key in safe:
            raise ValueError(f"Duplicate fixture path: {raw}")
        safe[key] = raw
    for key in safe:
        for parent in PurePosixPath(key).parents:
            if parent.as_posix() in safe:
                raise ValueError(f"File/directory collision: {key}")
    destination = Path(destination)
    destination.mkdir(parents=False, exist_ok=False)
    try:
        for raw, content in paths.items():
            path = destination / raw
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8", newline="\n") as f:
                f.write(content)
    except BaseException:
        # All or nothing: remove only the directory this call created.
        shutil.rmtree(destination, ignore_errors=True)
        raise
    return destination


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", nargs="?")
    p.add_argument("destination", nargs="?", type=Path)
    p.add_argument("--list", action="store_true")
    p.add_argument("--cases", type=Path, default=Path(__file__).with_name("cases.json"))
    a = p.parse_args()
    cases = load_cases(a.cases)
    if a.list:
        for key in sorted(cases):
            print(key)
        return
    if a.case not in cases or a.destination is None:
        p.error("Provide a known case and a new destination directory")
    try:
        materialize(cases[a.case], a.destination)
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
