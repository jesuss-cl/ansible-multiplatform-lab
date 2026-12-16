#!/usr/bin/env python3
"""Lee el árbol publicable, sin subprocesses, red ni escrituras.
Ejecutar con python -B. Requiere PyYAML y Jinja2 previamente instalados.
No es un escáner universal de secretos ni una prueba funcional de Ansible.
"""
from pathlib import Path
import configparser
import re
import sys

sys.dont_write_bytecode = True
try:
    import yaml
    from jinja2 import Environment, StrictUndefined
except ImportError:
    print("FAIL: faltan PyYAML/Jinja2; no se instala nada.")
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parents[1]
FAILURES = []
CHECKS = 0


def check(ok, label):
    global CHECKS
    CHECKS += 1
    if not ok:
        FAILURES.append(label)


class UniqueLoader(yaml.SafeLoader):
    pass


def unique_mapping(loader, node, deep=False):
    keys = [loader.construct_object(k, deep=deep) for k, _ in node.value]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate mapping key")
    return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def eligible(path):
    parts = path.relative_to(ROOT).parts
    ignored = {".git", ".venv", "venv", "__pycache__", ".cache", ".ansible",
               "artifacts", "backups"}
    return not any(p in ignored or p.startswith("._") for p in parts) and parts[:2] != ("inventories", "local")


def main():
    entries = [p for p in ROOT.rglob("*") if eligible(p)]
    check(not any(p.is_symlink() for p in entries), "árbol publicable sin symlinks")
    files = [p for p in entries if p.is_file() and not p.is_symlink()]
    parsed = {}
    for p in files:
        if p.suffix in {".yml", ".yaml"}:
            rel = p.relative_to(ROOT).as_posix()
            try:
                parsed[rel] = yaml.load(p.read_text(), Loader=UniqueLoader)
                check(True, "YAML " + rel)
            except Exception:
                check(False, "YAML inválido o duplicado: " + rel)
    if FAILURES:
        return
    cfg = configparser.ConfigParser()
    cfg.read(ROOT / "ansible.cfg")
    check(len([p for p in files if p.name == "ansible.cfg"]) == 1, "configuración única")
    check(cfg.getboolean("defaults", "host_key_checking"), "verificación SSH")
    check(cfg.getboolean("defaults", "deprecation_warnings"), "advertencias visibles")
    check(cfg.get("defaults", "callback_result_format") == "yaml", "callback correcto")
    for key in ["inventory", "roles_path"]:
        check((ROOT / cfg.get("defaults", key)).exists(), "ruta existente: " + key)

    inv = parsed["inventories/example/hosts.yml"]["all"]["children"]
    linux = inv["linux"]["children"]
    check(set(linux) == {"ubuntu", "fedora"}, "grupos Linux")
    check(set(inv) == {"linux", "windows"}, "controlador fuera de destinos")
    check(linux["ubuntu"]["hosts"]["ubuntu_server"]["ansible_host"] == "192.0.2.10", "Ubuntu ficticio")
    check(linux["fedora"]["hosts"]["fedora_server"]["ansible_host"] == "192.0.2.11", "Fedora ficticio")
    check(inv["windows"]["hosts"]["win11"]["ansible_host"] == "win11.lab.example", "Windows ficticio")
    check(parsed["inventories/example/group_vars/all.yml"]["lab_execution_authorized"] is False,
          "operaciones deshabilitadas")
    win = parsed["inventories/example/group_vars/windows.yml"]
    for key, expected in [("ansible_port", 5986), ("ansible_winrm_scheme", "https"),
                          ("ansible_winrm_transport", "ntlm"),
                          ("ansible_winrm_server_cert_validation", "validate"),
                          ("ansible_become", False)]:
        check(win.get(key) == expected, "Windows: " + key)

    targets = {
        "playbooks/primer_playbook.yml": "ubuntu",
        "playbooks/playbook_multiplataforma.yaml": "linux",
        "playbooks/playbook_con_rol.yaml": "linux",
        "playbooks/windows_setup.yml": "windows",
        "playbooks/maintenance.yml": "ubuntu",
        "tests/verify_linux.yml": "linux",
        "tests/verify_windows.yml": "windows",
    }
    for path, target in targets.items():
        play = parsed[path][0]
        check(play["hosts"] == target, "destino: " + path)
        check(play["gather_facts"] is False, "sin facts antes de autorización: " + path)
        first = play["pre_tasks"][0]
        imported = first.get("ansible.builtin.import_tasks", "")
        check(imported.endswith("tasks/authorize.yml"), "guard primero: " + path)
        check("always" in first.get("tags", []), "guard always: " + path)
        check((ROOT / path).parent.joinpath(imported).resolve().is_file(), "guard resoluble: " + path)
    guard = parsed["playbooks/tasks/authorize.yml"][0]
    check("ansible.builtin.assert" in guard, "guard local assert")
    check(any("lab_execution_authorized" in c for c in guard["ansible.builtin.assert"]["that"]),
          "guard exige habilitación")
    imports = [p["ansible.builtin.import_playbook"] for p in parsed["playbooks/site.yml"]]
    check("maintenance.yml" not in imports, "mantenimiento separado")
    check(all((ROOT / "playbooks" / p).is_file() for p in imports), "imports existentes")
    maint = parsed["playbooks/maintenance.yml"][0]["pre_tasks"][1]
    check("lab_maintenance_authorized" in maint["ansible.builtin.assert"]["that"],
          "mantenimiento requiere aprobación propia")
    handlers = {h["name"] for h in parsed["roles/apache/handlers/main.yml"]}
    for task in parsed["roles/apache/tasks/main.yml"]:
        if "notify" in task:
            check(task["notify"] in handlers, "handler: " + task["name"])
        if "ansible.builtin.template" in task:
            p = task["ansible.builtin.template"]
            check((p.get("owner"), p.get("group"), p.get("mode")) == ("root", "root", "0644"),
                  "permisos explícitos: " + task["name"])
    for path, obj in parsed.items():
        unsafe = []
        sensitive = []

        def visit(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    if key in {"shell", "command", "raw", "ansible.builtin.shell",
                               "ansible.builtin.command", "ansible.builtin.raw"}:
                        unsafe.append(key)
                    if isinstance(key, str) and re.search("password|passwd|token|secret", key, re.I):
                        sensitive.append(key)
                    visit(child)
            elif isinstance(value, list):
                for child in value:
                    visit(child)

        visit(obj)
        check(not unsafe, "sin comandos arbitrarios: " + path)
        check(not sensitive, "sin campos sensibles en YAML: " + path)
    env = Environment(undefined=StrictUndefined)
    template = env.from_string((ROOT / "roles/apache/templates/index.html.j2").read_text())
    defaults = parsed["roles/apache/defaults/main.yml"]
    for distro in ["Ubuntu", "Fedora"]:
        html = template.render(**defaults, ansible_facts={"hostname": "<lab-host>", "distribution": distro})
        check(distro in html and "&lt;lab-host&gt;" in html and "<lab-host>" not in html,
              "render y escape: " + distro)
    for p in files:
        if p.suffix in {".md", ".py"}:
            continue
        try:
            text = p.read_text()
            check(not re.search(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----", text),
                  "sin clave privada: " + p.relative_to(ROOT).as_posix())
        except UnicodeError:
            check(False, "binario inesperado: " + p.relative_to(ROOT).as_posix())
    print("YAML files:", len(parsed))
    print("Remote functional tests: NOT RUN")


try:
    main()
except Exception as exc:
    FAILURES.append("validación incompleta: " + type(exc).__name__)
for item in FAILURES:
    print("FAIL:", item)
print("Static checks:", CHECKS, "| failures:", len(FAILURES))
raise SystemExit(1 if FAILURES else 0)
