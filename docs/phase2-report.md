# Informe de fase 2 — saneamiento controlado

Fecha: 17 de noviembre de 2026.

> **Nota de contexto, diciembre de 2026.** Este informe se conserva como
> registro histórico: los estados pendientes que describe son los del 17 de
> noviembre de 2026. La autoría pública y la licencia MIT quedaron resueltas en
> la Parte 94, y la publicación en GitHub, autorizada por el titular, en la
> Parte 96. La rotación de las credenciales históricas sigue sin acreditarse.
> [publication.md](publication.md) recoge el estado actual de la publicación.

## Resultado

Copia de trabajo independiente preparada para revisión de portafolio.
El original académico y el respaldo privado conservan su contenido.
No se han instalado dependencias, conectado a destinos, operado Parallels,
inicializado Git ni publicado archivos.

La carpeta de trabajo y el respaldo se crearon fuera del original en una
ubicación temporal privada, porque no se dispone de escritura junto al
original. Deben trasladarse a almacenamiento local permanente. El respaldo
contiene credenciales originales y no pertenece al árbol publicable.

## Integridad

Se inventariaron 1497 archivos regulares y 1747 entradas, incluidos directorios
y enlaces. El respaldo se verificó por contenido, rutas, tipos, modos y enlaces.
Se comprobó que las copias iniciales no compartían inodos de archivos regulares
con el original. La comparación final del original incluye SHA-256, tamaños,
modos y fechas de modificación. No se certifica igualdad de ACL o xattrs.
Ver evidence/integrity-summary.json. Los manifests detallados son privados.

## Archivos originales

| Archivo | Tratamiento |
|---|---|
| ansible.cfg | Modificado |
| inventario/hosts.ini | Retirado de la copia |
| playbooks/ansible.cfg | Retirado de la copia |
| playbooks/inventario.ini | Retirado de la copia |
| playbooks/playbook_con_rol.yaml | Modificado |
| playbooks/playbook_multiplataforma.yaml | Modificado |
| playbooks/primer_playbook.yml | Modificado |
| playbooks/windows_setup.yml | Modificado |
| roles/apache/README.md | Modificado |
| roles/apache/defaults/main.yml | Modificado |
| roles/apache/handlers/main.yml | Modificado |
| roles/apache/meta/main.yml | Modificado |
| roles/apache/tasks/main.yml | Modificado |
| roles/apache/templates/index.html.j2 | Modificado |
| roles/apache/tests/inventory | Retirado de la copia |
| roles/apache/tests/test.yml | Retirado de la copia |
| roles/apache/vars/main.yml | Modificado |

El venv copiado, los metadatos del sistema y las carpetas vacías académicas
sin función en la nueva estructura se retiraron exclusivamente de la copia.
El respaldo conserva todo. No se ha borrado nada del original.

## Archivos nuevos

La lista siguiente cubre la configuración, código, documentación y evidencias
presentes al cierre de esta fase; este informe también es nuevo.

- .gitignore
- LICENSE.md
- README.md
- collections/requirements.yml
- docs/architecture.md
- docs/decisions.md
- docs/evidence/README.md
- docs/evidence/integrity-summary.json
- docs/evidence/local-validation.txt
- docs/publication.md
- docs/security.md
- docs/setup.md
- docs/testing.md
- docs/troubleshooting.md
- inventories/example/group_vars/all.yml
- inventories/example/group_vars/linux.yml
- inventories/example/group_vars/windows.yml
- inventories/example/hosts.yml
- playbooks/maintenance.yml
- playbooks/site.yml
- playbooks/tasks/authorize.yml
- requirements.txt
- scripts/validate_ansible.py
- scripts/validate_static.py
- tests/verify_linux.yml
- tests/verify_windows.yml
- docs/phase2-report.md

## Correcciones

- Inventario canónico ficticio, sin contraseñas ni cuentas personales.
- Configuración única, roles_path explícito y clave de callback correcta.
- Destinos ubuntu/linux/windows coherentes; controlador fuera del inventario.
- SSH con host keys y WinRM con HTTPS, NTLM y certificados validados.
- Módulos con nombres completos, facts explícitos y permisos HTML.
- Mantenimiento dist separado del despliegue normal.
- Guard de habilitación antes de recopilar facts; mantenimiento con guard propio.
- README del rol y metadatos completos con atribución pública provisional.
- Dependencias directas declaradas, sin copiar el venv del equipo.
- Pruebas de inspección preparadas para Linux/Windows, no ejecutadas.
- Scripts locales de análisis y resolución Ansible, sin instalaciones ni red.
- Documentación de arquitectura, seguridad, instalación, pruebas y publicación.

Se mantienen los reinicios de Apache por cambio de página para conservar el
comportamiento del TFG; optimizarlos queda pendiente de pruebas. No se han
introducido otros servicios, nuevas plataformas ni aprovisionamiento de VM.

## Evidencias locales

La ejecución completa consta en evidence/local-validation.txt:
validación de 19 YAML, render Jinja2 sintético para Ubuntu/Fedora y escape HTML,
coherencia de inventario y handlers, 8 análisis de sintaxis y 8 listados de hosts.
La ejecución final registró 146 comprobaciones estáticas sin fallos y 18
comandos/procesos locales con salida 0 (incluida la versión del entorno).
También se verificaron los enlaces Markdown y la sintaxis Python de los scripts.
El script también registra versiones del entorno. No equivale a ansible-lint,
validación funcional de módulos ni despliegue real.

Se comparó cada archivo publicable con los valores de contraseña del original
sin imprimirlos; no se encontraron coincidencias. También se comprobó la
ausencia de los usuarios, destinos y ruta absoluta originales. Esto no sustituye
una auditoría universal de secretos.

## Pendientes y riesgos

- Traslado a una ubicación permanente.
- Identificación y revisión de soporte de versiones reales de las VM.
- Credenciales históricas sin rotar; el original y respaldo siguen siendo privados.
- SSH, sudo, WinRM, certificados, red, firewall y SELinux no validados en destinos.
- Dependencias transitivas no bloqueadas; instalación limpia no ensayada.
- Pruebas funcionales e idempotencia no ejecutadas.
- La página Apache sigue siendo HTTP y muestra hostname/distribución.
- El guard es prevención de accidentes, no una frontera de seguridad.
- Autoría pública y licencia de código abierto pendientes de decisión.
- Exclusiones Git preparadas, pero índice e historial inexistentes y no revisados.
- Memoria académica y capturas no disponibles en esta carpeta.

## Preparación para GitHub

Apta para revisión local de una versión saneada. No debe presentarse como
validada en VM o lista para producción. Publicación no realizada ni autorizada.
Consultar publication.md para la revisión previa.

## Siguiente fase propuesta

Primero preflight operativo limitado, una VM cada vez: identidad, recursos,
versiones, conectividad y confianza. No modificar cuentas, certificados,
firewall o servicios sin un alcance adicional aprobado.

Después, con respaldo/snapshot autorizado, aplicar un play a un destino,
verificar resultados y repetir para medir idempotencia. Ubuntu, Fedora y
Windows se prueban por separado. maintenance.yml queda fuera.
El procedimiento detallado está en testing.md.
