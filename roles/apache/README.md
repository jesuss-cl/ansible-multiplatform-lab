# Rol apache

Instala y habilita Apache en Ubuntu o Fedora y publica una página HTML generada
con Jinja2 en /var/www/html/index.html. Conserva las seis tareas principales del
TFG, con módulos explícitos, facts bajo ansible_facts y permisos definidos.

## Requisitos

- ansible-core 2.20.5 como referencia local; mínimo declarado 2.20.
- Facts disponibles, Python remoto y dependencias del gestor APT/DNF.
- Ubuntu o Fedora; otras distribuciones se rechazan.
- Privilegios para paquetes, servicios y /var/www/html.
- Validación funcional por versión del invitado todavía pendiente.

## Variables

| Variable | Predeterminado | Uso |
|---|---|---|
| apache_page_title | Servidor automatizado | Título HTML |
| apache_page_heading | Servidor configurado con Ansible | Encabezado |
| apache_cache_valid_time | 3600 | Vigencia de la caché APT en segundos |

El contenido variable se escapa para HTML. El hostname y la distribución se
incluyen con finalidad didáctica; no publicar esa página en Internet sin revisar
qué información expone.

## Comportamiento

Ubuntu utiliza apache2; Fedora, httpd. La página queda con propietario root,
grupo root y modo 0644. El servicio queda iniciado y habilitado.

Se mantienen los handlers originales: un cambio de página notifica el reinicio
del servicio de su distribución. Un HTML estático no necesita ese reinicio,
pero eliminarlo se pospone para minimizar cambios funcionales en esta fase.
No hay tareas que deshabiliten SELinux o firewall.

El rol no gestiona TLS web, virtual hosts, puertos, backups ni firewall.
Aplicarlo sobrescribe /var/www/html/index.html: antes de una prueba real debe
comprobarse si contiene datos que haya que preservar.

## Uso

El punto de entrada controlado es playbooks/playbook_con_rol.yaml.
Este playbook exige habilitación explícita antes de recopilar facts y elevar
operaciones remotas. El rol por sí solo no incorpora esa barrera: quien lo
incluya en otro playbook debe establecer su propio control de ejecución.

## Validación

Análisis de sintaxis y render sintético disponibles en scripts/; la validación
local de V12, como antes la de V9, los superó sin conectar con los sistemas
administrados.
tests/verify_linux.yml comprueba posteriormente servicio, permisos y HTTP. En
la regresión funcional histórica completó sus 9 tareas en Ubuntu Server y sus
9 tareas en Fedora Server. Esa verificación examinó el estado resultante y no
acredita por sí misma una nueva aplicación completa del rol. La idempotencia
sigue pendiente: debe demostrarse con dos ejecuciones consecutivas sobre un
destino autorizado.

## Metadatos

Autor: Jesús Cantos López. Licencia: MIT, la del proyecto; consultar
LICENSE.md en la raíz. Sin dependencias de otros roles. Los archivos
defaults/main.yml, meta/main.yml y vars/main.yml conservan la cabecera SPDX
MIT-0 de la plantilla de ansible-galaxy role init como indicación de su
origen.
