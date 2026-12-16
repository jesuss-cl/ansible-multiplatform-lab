#!/usr/bin/env python3
"""Validacion local: comprobaciones estaticas, sintaxis y destinos.

No ejecuta tareas remotas ni instala dependencias.
Utiliza exclusivamente el inventario de ejemplo.
"""

import argparse
import importlib.util
import os
import subprocess
import sys
import tempfile

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


class PrerequisiteError(Exception):
    """Prerrequisito ausente, incorrecto o ambiguo."""


def required_version():
    import yaml

    try:
        document = yaml.safe_load(
            (ROOT / "collections/requirements.yml").read_text(
                encoding="utf-8"
            )
        )

        matches = [
            entry["version"]
            for entry in document["collections"]
            if entry["name"] == "ansible.windows"
        ]

        if (
            len(matches) != 1
            or not isinstance(matches[0], str)
            or not matches[0]
        ):
            raise PrerequisiteError(
                "Se requiere una version explicita de ansible.windows."
            )

        return matches[0]

    except (OSError, ValueError, KeyError, TypeError,
            yaml.YAMLError) as exc:
        raise PrerequisiteError(
            "No se pudo interpretar collections/requirements.yml."
        ) from exc


def check_collection(path, version):
    import json

    try:
        path = path.resolve(strict=True)

        manifest = (
            path / "ansible_collections/ansible/windows/MANIFEST.json"
        )

        if (
            not manifest.is_file()
            or manifest.is_symlink()
            or not manifest.resolve().is_relative_to(path)
        ):
            raise PrerequisiteError(
                "No se encontro el manifiesto esperado de ansible.windows."
            )

        info = json.loads(
            manifest.read_text(encoding="utf-8")
        )["collection_info"]

        if (
            info["namespace"] != "ansible"
            or info["name"] != "windows"
            or info["version"] != version
        ):
            raise PrerequisiteError(
                "Identidad o version incorrecta de ansible.windows."
            )

        return path

    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise PrerequisiteError(
            "Ruta o manifiesto de coleccion incorrecto."
        ) from exc


def select_collection(explicit, version):
    configured = (
        explicit if explicit is not None
        else os.environ.get("ANSIBLE_COLLECTIONS_PATH")
    )

    if configured is not None:
        if (
            not configured
            or os.pathsep in configured
            or not Path(configured).is_absolute()
        ):
            raise PrerequisiteError(
                "Indique una unica ruta absoluta de colecciones."
            )

        return check_collection(Path(configured), version)

    candidates = [
        ROOT / ".venv/collections",
        *(Path(path) for path in sys.path if path),
    ]

    discovered = {
        path.resolve()
        for path in candidates
        if (
            path / "ansible_collections/ansible/windows/MANIFEST.json"
        ).is_file()
    }

    if len(discovered) != 1:
        raise PrerequisiteError(
            "Coleccion ausente o ambigua. Use --collections-path."
        )

    return check_collection(discovered.pop(), version)


def build_env(local, collection):
    for name in ("home", "tmp"):
        (local / name).mkdir(mode=0o700)

    return {
        "PATH": os.defpath,
        "LANG": "en_US.UTF-8",
        "LC_ALL": "en_US.UTF-8",
        "HOME": str(local / "home"),
        "TMPDIR": str(local / "tmp"),
        "PYTHONDONTWRITEBYTECODE": "1",
        "ANSIBLE_CONFIG": str(ROOT / "ansible.cfg"),
        "ANSIBLE_HOME": str(local),
        "ANSIBLE_LOCAL_TEMP": str(local / "tmp"),
        "ANSIBLE_COLLECTIONS_PATH": str(collection),
        "ANSIBLE_COLLECTIONS_SCAN_SYS_PATH": "False",
        "ANSIBLE_HOST_KEY_CHECKING": "True",
        "ANSIBLE_INVENTORY_ENABLED": "yaml",
        "ANSIBLE_INVENTORY_CACHE": "False",
        "ANSIBLE_CACHE_PLUGIN": "memory",
        "ANSIBLE_LOAD_CALLBACK_PLUGINS": "False",
        "ANSIBLE_STDOUT_CALLBACK": "default",
        "ANSIBLE_NOCOLOR": "1",
        "OBJC_DISABLE_INITIALIZE_FORK_SAFETY": "yes",
    }


def build_commands():
    python = [sys.executable, "-I", "-B"]

    commands = [
        (
            "static-validator",
            python + [str(ROOT / "scripts/validate_static.py")]
        ),
        (
            "ansible-version",
            python + ["-m", "ansible.cli.adhoc", "--version"]
        ),
    ]

    playbooks = sorted([
        *ROOT.joinpath("playbooks").glob("*.yml"),
        *ROOT.joinpath("playbooks").glob("*.yaml"),
        *ROOT.joinpath("tests").glob("*.yml"),
    ])

    for playbook in playbooks:
        if any(
            part.startswith("._")
            for part in playbook.relative_to(ROOT).parts
        ):
            continue

        rel = playbook.relative_to(ROOT).as_posix()

        for label, flag in (
            ("syntax", "--syntax-check"),
            ("hosts", "--list-hosts"),
        ):
            commands.append((
                f"{label}:{rel}",
                python + [
                    "-m", "ansible.cli.playbook",
                    "-i", "inventories/example/hosts.yml",
                    flag, rel,
                ]
            ))

    return commands


def redact(output, local, collection):
    replacements = {
        str(ROOT): "<PROJECT>",
        str(local): "<LOCAL_RUNTIME>",
        str(sys.prefix): "<PYTHON_ENV>",
        str(collection): "<COLLECTIONS>",
    }

    for old in sorted(replacements, key=len, reverse=True):
        output = output.replace(old, replacements[old])

    return output


def run_check(label, args, env, local, collection):
    print("CHECK", label)

    try:
        result = subprocess.run(
            args,
            cwd=ROOT,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
        )

    except subprocess.TimeoutExpired:
        print("FAIL: timeout")
        return False

    except (OSError, UnicodeError) as exc:
        print("FAIL:", type(exc).__name__)
        return False

    print("EXIT", result.returncode)

    output = "\n".join(
        text for text in (result.stdout, result.stderr)
        if text
    )

    print(redact(output, local, collection).strip())

    return result.returncode == 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validacion local profesional de Ansible."
    )

    parser.add_argument(
        "--collections-path",
        help="Ruta absoluta a la raiz de colecciones Ansible."
    )

    args = parser.parse_args(argv)

    if (
        importlib.util.find_spec("ansible") is None
        or importlib.util.find_spec("yaml") is None
    ):
        print("FAIL: faltan Ansible o PyYAML en este Python.")
        return 2

    try:
        version = required_version()
        collection = select_collection(
            args.collections_path, version
        )

        with tempfile.TemporaryDirectory(
            prefix="ansible-static-"
        ) as scratch:

            local = Path(scratch)
            env = build_env(local, collection)
            commands = build_commands()

            failures = 0
            executed = 0

            for label, command in commands:

                executed += 1

                passed = run_check(
                    label, command, env, local, collection
                )

                failures += int(not passed)

                if not passed and label in {
                    "static-validator", "ansible-version"
                }:
                    print("STOP: fallo de una comprobacion inicial.")
                    break

            print(
                f"SUMMARY: {executed} local checks; "
                f"{failures} failed"
            )

            if executed != len(commands):
                print(
                    "Checks not run:",
                    len(commands) - executed
                )

            print("Remote functional tests: NOT RUN")

            return 1 if failures else 0

    except PrerequisiteError as exc:
        print("FAIL:", exc)
        return 2

    except (OSError, UnicodeError) as exc:
        print("FAIL: local infrastructure:", type(exc).__name__)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
