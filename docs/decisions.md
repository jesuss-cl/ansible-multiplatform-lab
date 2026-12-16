# Decisiones de fase 2

| Cambio | Motivo y alcance |
|---|---|
| Inventarios INI reemplazados por uno YAML de ejemplo | Unificar grupos y retirar datos privados |
| Una única configuración | Evitar comportamiento distinto según cwd |
| roles_path explícito | Resolver el rol situado en la raíz |
| ubuntuserver pasa al grupo ubuntu | Corregir destino inexistente |
| Play de htop limitado a linux | Evitar gestionar macOS/Windows con sudo y módulos Linux |
| Módulos con nombre completo | Resolver de forma explícita builtins y ansible.windows |
| ansible_facts en condiciones y plantilla | Evitar dependencia de variables de facts inyectadas |
| upgrade: dist separado | Evitar actualizaciones generales en un despliegue normal |
| Apache sale de primer_playbook | Su responsabilidad queda en el rol existente |
| Caché APT con vigencia | Evitar actualizaciones innecesarias en ejecuciones consecutivas |
| Permisos HTML definidos | Convergencia explícita de propietario, grupo y modo |
| Escape HTML y UTF-8 | Plantilla segura y caracteres españoles correctos |
| Guard antes de facts | Prevenir ejecución accidental de los puntos de entrada |
| Tests scaffold sustituidos | Evitar sugerir root sobre localhost como prueba segura |
| venv excluido | El entorno del equipo no es una dependencia reproducible |
| Handlers conservados | Mantener comportamiento original hasta probarlo |

No se añaden servicios, se cambia de servidor web ni se reestructura el rol
en una abstracción compleja. Se conservan los nombres de los cuatro playbooks
académicos para facilitar su trazabilidad.

No se instaló software ni se generó un lock completo. Las versiones directas
se tomaron del entorno disponible para las comprobaciones locales.

El párrafo anterior describe exclusivamente la fase 2. Con posterioridad, una
reconstrucción aislada en macOS ARM64 con Python 3.14.4 instaló, desde
artefactos verificados, las 18 dependencias Python de la referencia y
ansible.windows 3.5.0. Esa referencia, con sus hashes SHA-256, los
procedimientos propuestos y sus límites figuran en [setup.md](setup.md).
