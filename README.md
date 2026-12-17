![Cabecera de Ansible Multiplatform Lab, «Infrastructure Automation» para Linux, Windows y macOS, con un esquema conceptual de un controlador conectado con tres sistemas administrados](docs/assets/banner.svg)

# Ansible Multiplatform Lab

> **[Explorar el escaparate interactivo →](https://jesuss-cl.github.io/ansible-multiplatform-lab/)**
>
> Arquitectura, seis diagramas ampliables y los ocho playbooks en una página
> web. Es una demostración documental: no está conectada a ninguna
> infraestructura real ni ejecuta Ansible.

Laboratorio de automatización de infraestructura con Ansible que configura
Ubuntu Server, Fedora Server y Windows 11 desde un controlador macOS, mediante
SSH y WinRM sobre HTTPS. Deriva del TFG de ASIR «Implementación de un Entorno
Multiplataforma Automatizado con Ansible»: conserva su rol Apache y sus tareas
principales, e incorpora inventario de ejemplo, configuración coherente,
validación local y documentación de seguridad.

| Ámbito | Resumen |
|---|---|
| Controlador | macOS ARM64 con ansible-core en un entorno Python aislado |
| Sistemas administrados | Ubuntu Server y Fedora Server por SSH; Windows 11 por WinRM sobre HTTPS |
| Automatización | Inventario de ejemplo, ocho playbooks, rol apache y guarda de autorización previa |
| Herramientas de ejecución | Python, ansible-core, pywinrm, PyYAML, Jinja2, ansible.windows y un cliente SSH |
| Herramientas de documentación | Mermaid CLI y Mermaid, con Node.js, Puppeteer y Chrome, solo para generar los diagramas SVG; no son dependencias del laboratorio |

**Navegación:** [Estado y resultados](#estado-y-resultados-acreditados) ·
[Propósito](#propósito) · [Arquitectura](#arquitectura) ·
[Qué automatiza](#qué-automatiza) · [Playbooks](#playbooks-disponibles) ·
[Inicio seguro](#inicio-seguro) · [Validación y pruebas](#validación-y-pruebas) ·
[Seguridad](#inventario-y-seguridad) · [Escaparate](#escaparate-interactivo) ·
[Documentación](#documentación) · [Limitaciones](#dependencias-y-limitaciones)

**Documentación técnica:** [Arquitectura y diagramas](docs/architecture.md) ·
[Instalación](docs/setup.md) · [Seguridad](docs/security.md) ·
[Pruebas](docs/testing.md) · [Diagnóstico](docs/troubleshooting.md) ·
[Publicación](docs/publication.md) ·
[Política de seguridad](SECURITY.md)

## Estado y resultados acreditados

Las cifras de validación local de este conjunto corresponden a la línea base
V12, consolidada y certificada durante la Parte 93 con el inventario ficticio
y sin conexión con los sistemas administrados. Esos resultados no se
extienden a modificaciones posteriores, que requieren una nueva validación: la
de V15, la versión que incluye este documento, figura en una fila propia.
Las revisiones V13 a V15 incorporan la licencia MIT, la autoría pública, nuevas
exclusiones de .gitignore, la política de seguridad y la preparación del
escaparate para GitHub Pages. No modifican playbooks, inventarios, tareas,
handlers, plantillas, validadores ni dependencias: en el rol solo cambian los
metadatos de autoría y licencia. El laboratorio cuenta también con una
regresión funcional histórica satisfactoria sobre Ubuntu Server, Fedora Server
y Windows 11, anterior a V9, que no se ha repetido sobre las líneas base
posteriores.

| Evidencia | Resultado | Contexto |
|---|---|---|
| Integridad | 49/49 archivos profesionales verificados frente al manifiesto; 21/21 directorios de referencia presentes | V12 (Parte 93) |
| Validador estático | 156/156 controles; 19/19 archivos YAML | V12 (Parte 93); es una de las 18 comprobaciones locales y sus controles no se suman a ellas |
| Comprobaciones locales | 18/18: validador estático, versión de Ansible, 8 --syntax-check y 8 --list-hosts | V12 (Parte 93); inventario ficticio, sin ejecutar tareas ni conectar con los sistemas |
| Escaparate e imágenes | 20/20 destinos locales del escaparate válidos; 7/7 imágenes SVG coincidentes con el manifiesto | V12 (Parte 93) |
| Validación local de V15 | 52 archivos profesionales; 158/158 controles estáticos; 19/19 archivos YAML; 18/18 comprobaciones locales; 9/9 destinos locales del escaparate | V15 (Parte 97); inventario ficticio, sin ejecutar tareas ni conectar con los sistemas. Los dos controles añadidos corresponden a docs/index.html y docs/.nojekyll; hay menos destinos locales porque los documentos se enlazan en GitHub |
| Dependencias Python | 18/18 verificadas por versión | Histórica: validaciones de V9, V10 y V11; no repetida sobre V12 |
| Regresión funcional | 23 tareas de verificación satisfactorias: 9 en Ubuntu Server, 9 en Fedora Server y 5 en Windows 11 | Histórica, anterior a V9; no repetida sobre V9 ni sobre líneas base posteriores |

Sobre V12 y las líneas base posteriores no se han ejecutado pruebas
funcionales remotas. «Vn» identifica las líneas base internas sucesivas del
conjunto profesional, cada una verificada frente a su propio manifiesto, y
«Parte N», la etapa de desarrollo en la que se obtuvo un resultado; ninguna de
las dos es un número de versión pública. La primera línea base publicada en
GitHub fue V14. Las anteriores conservan sus propias cifras como históricas:
39 archivos y 146 controles estáticos en V9 y V10, y 46 archivos y 153
controles en V11.

Las cifras proceden de contextos distintos y no deben sumarse. La regresión
comprobó el estado resultante de sistemas ya preparados: no equivale a un
aprovisionamiento completo desde cero ni demuestra la idempotencia universal,
y ninguna validación local demuestra el funcionamiento remoto.
[Validación y pruebas](#validación-y-pruebas) y [docs/testing.md](docs/testing.md)
detallan el alcance de cada resultado.

## Propósito

En infraestructuras con sistemas heterogéneos, la administración manual obliga
a repetir pasos distintos en cada plataforma: las configuraciones divergen,
aumenta la probabilidad de errores y cuesta reconstruir qué se cambió, dónde y
por qué.

Ansible permite describir muchas de esas operaciones como estado deseado en
playbooks y roles reutilizables, aplicarlas a los grupos de un inventario y
coordinarlas desde un único controlador mediante SSH y WinRM, sin agentes en
los sistemas administrados. Este laboratorio aplica ese enfoque a utilidades
base, a Apache con una página generada por plantilla y a una configuración
básica de Windows.

Este conjunto profesional de archivos está separado del directorio histórico
original del TFG; el inventario real y las credenciales se gestionan fuera de
él. Los archivos publicables se seleccionan mediante una lista explícita
revisada, no solo mediante las exclusiones de .gitignore, y el índice y el
historial de cualquier repositorio que aloje el conjunto deben auditarse
antes de cada publicación.

Los validadores comprueban sintaxis y destinos sin conectarse a los sistemas
administrados, y las versiones de referencia están fijadas. Los plays del
proyecto incorporan, antes de sus tareas operativas, una comprobación
preventiva de autorización general (lab_execution_authorized); el
mantenimiento exige además una condición propia (lab_maintenance_authorized).
Estas guardas reducen el riesgo de ejecuciones accidentales, pero no
constituyen una frontera de seguridad absoluta.

## Objetivos

- Automatizar operaciones Linux y Windows con inventarios, playbooks y un rol
  reutilizable.
- Validar antes de operar, sin conexión con los sistemas administrados.
- Separar la configuración privada, proteger credenciales y verificar la
  identidad de cada sistema remoto.
- Mantener un entorno reproducible y documentar decisiones, riesgos y límites.

## Evolución del proyecto

**Origen académico.** El laboratorio nació en el TFG de ASIR como un conjunto
de máquinas virtuales Linux y Windows administradas con Ansible desde macOS.
Sus cuatro playbooks conservan el nombre original para facilitar la
trazabilidad, y el rol Apache se mantiene con correcciones.

**Profesionalización.** El código destinado a publicación se separó de la
información operativa y se saneó: un inventario de ejemplo sin datos reales
sustituyó a los originales, la configuración se unificó y una comparación
SHA-256 confirmó que el original académico seguía intacto.

**Administración Linux.** Ubuntu y Fedora comparten playbooks y rol: utilidades
instaladas con APT o DNF, Apache como apache2 o httpd, una página Jinja2 con
escape HTML y permisos explícitos, y verificación de servicio, permisos y
respuesta HTTP.

**Administración Windows.** La gestión remota usa WinRM sobre HTTPS con
NTLM, validación de certificado y la colección ansible.windows; el archivo
creado se verifica mediante SHA-256. Antes de la línea base V9, una regresión
funcional satisfactoria sobre tres sistemas administrados completó 23 tareas
de verificación, con comprobaciones de servicios Linux, contenido web y
administración Windows. Sus registros detallados se conservan de forma
privada; docs/evidence incluye un resumen saneado.

**Seguridad, calidad y reproducibilidad.** Se reforzaron la verificación de
identidades y las comprobaciones preventivas de autorización, y se incorporaron
dos validadores locales. Históricamente, un entorno Python aislado se
reconstruyó de forma reproducible en macOS ARM64, con 18 dependencias
instaladas desde artefactos verificados y 608 archivos declarados de
ansible.windows comprobados criptográficamente, y se superaron 17 de 17 casos
de exclusión Git en un repositorio temporal de prueba. La validación local de
V9 registró 146 de 146 controles estáticos superados, sintaxis y destinos
correctos en los 8 playbooks y 18 dependencias Python verificadas por
versión; la de V12, sobre un conjunto ampliado a 49 archivos, registró 156 de
156 controles y las mismas 18 comprobaciones locales.

**Documentación y portafolio.** La documentación de arquitectura, seguridad,
instalación, pruebas, diagnóstico y publicación, junto con el índice de
evidencias saneadas, distingue lo comprobado de lo pendiente.

Estas evidencias tienen límites: el análisis de sintaxis no demuestra el
funcionamiento remoto; la regresión histórica no se ha repetido sobre V9 ni
sobre las líneas base posteriores, no equivale a reconstruir todos los
sistemas desde cero ni demuestra idempotencia universal; las auditorías
heurísticas de secretos no garantizan la ausencia absoluta de información
sensible; y la reconstrucción solo se ha comprobado en macOS ARM64. Las
credenciales históricas, conservadas fuera de este conjunto, no constan como
rotadas, y el índice y el historial de cualquier repositorio Git que aloje el
conjunto requieren su propia auditoría.

## Competencias técnicas demostradas

| Área | Evidencia en el proyecto |
|---|---|
| Administración Linux | Paquetes con APT y DNF, Apache habilitado y verificación de servicio, permisos y HTTP |
| Administración Windows | ansible.windows sobre WinRM HTTPS y verificación SHA-256 |
| Ansible | Inventario YAML por grupos, playbooks combinados en site.yml y rol apache con handlers |
| Configuración declarativa | Estados deseados, condiciones sobre ansible_facts y plantilla Jinja2 con escape HTML |
| Administración remota | SSH y WinRM sobre HTTPS con verificación obligatoria de host keys y certificado |
| Protección de credenciales | La documentación contempla solicitudes interactivas de credenciales y Ansible Vault; .gitignore excluye el inventario privado y las claves |
| Validación automatizada | Scripts Python validate_static.py y validate_ansible.py |
| Reproducibilidad e integridad | Versiones fijadas y referencias SHA-256 |
| Gestión controlada de cambios | Comprobaciones preventivas de autorización, condición propia para el mantenimiento y decisiones registradas |
| Documentación técnica | Arquitectura, seguridad, instalación, pruebas, diagnóstico y publicación |

Es un laboratorio de demostración de competencias, no una infraestructura de
producción ni un servicio desplegado para clientes.

## Arquitectura

![Diagrama de la arquitectura física conceptual: en el anfitrión macOS ARM64, el controlador Ansible, fuera de las máquinas virtuales, se conecta por SSH con Ubuntu Server y Fedora Server y por WinRM sobre HTTPS con Windows 11, alojados en Parallels Desktop; Ubuntu Desktop y Fedora Desktop quedan fuera del alcance, sin conexiones](docs/assets/diagrams/01-physical-architecture.svg)

*Arquitectura física conceptual, no un plano de red.
[docs/architecture.md](docs/architecture.md) reúne los seis diagramas con su
fuente Mermaid, su interpretación y sus límites.*

En el entorno validado históricamente, un controlador macOS ARM64 ejecuta
ansible-core sobre Python y se conecta bajo demanda a tres máquinas virtuales:

| Sistema administrado | Grupos | Alias de ejemplo | Conexión |
|---|---|---|---|
| Ubuntu Server | ubuntu, linux | ubuntu_server | SSH con host key verificada y elevación sudo |
| Fedora Server | fedora, linux | fedora_server | SSH con host key verificada y elevación sudo |
| Windows 11 | windows | win11 | WinRM sobre HTTPS (5986), NTLM y certificado validado |

Los alias proceden del inventario de ejemplo, con direcciones ficticias; la
infraestructura operativa se describe en un inventario privado ajeno a este
conjunto. El controlador no es un destino gestionado, aunque realiza las
consultas HTTP de verificación.

Ansible no requiere agentes propios permanentes en los sistemas administrados.
Según el módulo y el tipo de conexión, puede transferir o ejecutar código
temporal en el destino. Aun así, cada destino necesita servicios previos: SSH, Python, sudo
y acceso a repositorios de paquetes en Linux; PowerShell, un listener WinRM
HTTPS con certificado de confianza y una cuenta autorizada en Windows. El
controlador requiere además pywinrm y la colección ansible.windows.

## Componentes y organización

| Componente | Ubicación | Función |
|---|---|---|
| Configuración | ansible.cfg | Configuración única: inventario de ejemplo por defecto, roles_path y verificación de host keys |
| Inventario de ejemplo | inventories/example/hosts.yml | Grupos ubuntu y fedora dentro de linux, y windows |
| Variables de grupo | inventories/example/group_vars/ | all: autorización desactivada; linux: SSH y sudo; windows: WinRM HTTPS |
| Playbooks | playbooks/ | Cinco playbooks operativos y site.yml como orquestador |
| Tareas compartidas | playbooks/tasks/authorize.yml | Comprobación preventiva de autorización que importa cada play |
| Rol | roles/apache/ | Tareas, valores por defecto y metadatos de Apache para Ubuntu y Fedora |
| Handlers | roles/apache/handlers/main.yml | Reinicio de apache2 o httpd cuando cambia la página |
| Plantilla Jinja2 | roles/apache/templates/index.html.j2 | Página HTML con contenido escapado |
| Verificación | tests/ | verify_linux.yml y verify_windows.yml, que consultan el estado sin cambiar la configuración |
| Validadores locales | scripts/ | validate_static.py y validate_ansible.py, sin conexión con los sistemas |
| Dependencias | requirements.txt, collections/requirements.yml | Versiones directas de Python y de ansible.windows |
| Documentación | docs/ | Arquitectura, seguridad, pruebas, decisiones y evidencias saneadas |

## Qué automatiza

### Linux: Ubuntu y Fedora

Cada play Linux comprueba la distribución antes de operar y adapta los módulos
a ella:

| Aspecto | Ubuntu | Fedora |
|---|---|---|
| Gestión de paquetes | ansible.builtin.apt; al configurar, la caché solo se renueva si supera 3600 s | ansible.builtin.dnf |
| Utilidades | curl, wget, git, htop, vim y net-tools | htop |
| Paquete y servicio web | apache2 | httpd |
| Página | /var/www/html/index.html, root:root, modo 0644 | Misma ruta, propietario y modo |
| Handler | Reinicia apache2 | Reinicia httpd |
| Mantenimiento | upgrade: dist en un playbook separado | No incluido |

El rol apache reúne la lógica web reutilizable: instala el paquete, inicia y
habilita el servicio y genera la página desde index.html.j2, con escape HTML
del título, el encabezado, el hostname y la distribución. El reinicio al
cambiar la página se hereda del TFG, aunque un HTML estático no lo requiera.
tests/verify_linux.yml comprueba el servicio, el propietario y el modo de la
página, y una respuesta HTTP 200 con el contenido esperado, consultada desde el
controlador.

### Windows 11

windows_setup.yml usa ansible.windows sobre WinRM HTTPS: win_file crea
C:\\Ansible y win_copy escribe un texto fijo en C:\\Ansible\\prueba.txt.
tests/verify_windows.yml comprueba la carpeta y compara el SHA-256 del archivo
con el del texto esperado. El alcance no incluye Active Directory, GPO, WSUS,
despliegue de aplicaciones ni administración de dominios.

### Alcance y preparación

El código no aprovisiona las máquinas virtuales ni prepara su acceso remoto.
Una instalación nueva exige preparar manualmente los sistemas, SSH con huellas
verificadas, cuentas con privilegios adecuados, el listener WinRM HTTPS con su
certificado y el firewall. El laboratorio existente ya contaba con esa
preparación cuando superó la regresión funcional histórica, pero no se ha
comprobado una reconstrucción integral de todos los sistemas desde cero. No se
presentan como validadas las cinco VM del proyecto académico, y la página HTTP
es una demostración sin TLS web.

## Playbooks disponibles

| Archivo | Destino | Finalidad | Tipo |
|---|---|---|---|
| playbooks/primer_playbook.yml | ubuntu | Utilidades base con APT | Configuración |
| playbooks/playbook_multiplataforma.yaml | linux | htop con APT o DNF | Configuración |
| playbooks/playbook_con_rol.yaml | linux | Apache mediante el rol apache | Configuración |
| playbooks/windows_setup.yml | windows | Carpeta y archivo con ansible.windows | Configuración |
| playbooks/site.yml | ubuntu, linux, linux, windows | Importa en orden los cuatro playbooks anteriores | Orquestación |
| playbooks/maintenance.yml | ubuntu | Actualización general de paquetes con autorización adicional | Mantenimiento |
| tests/verify_linux.yml | linux | Servicio, permisos y respuesta HTTP | Verificación |
| tests/verify_windows.yml | windows | Carpeta, archivo y SHA-256 | Verificación |

site.yml no contiene plays propios: importa cuatro, por lo que los listados de
los ocho playbooks suman 11 plays sobre siete distintos. maintenance.yml queda
fuera de site.yml y de toda ejecución general.

## Flujo de automatización

1. **Preparación.** Entorno Python aislado con dependencias fijadas en el
   controlador y servicios previos en los destinos.
2. **Selección de destinos.** ansible.cfg usa por defecto el inventario
   ficticio; una operación real exige el inventario privado, y conviene acotar
   los destinos por grupo o alias.
3. **Validación local.** validate_static.py analiza los archivos;
   validate_ansible.py ejecuta --syntax-check, que comprueba la sintaxis y la
   resolución de roles, imports y módulos, y --list-hosts, que muestra los
   destinos de cada play. Ninguno conecta con los sistemas ni demuestra el
   funcionamiento remoto. Se ejecutan manualmente: los playbooks no los exigen
   y el proyecto aún no dispone de integración continua.
4. **Autorización preventiva.** Cada play importa primero
   playbooks/tasks/authorize.yml, que exige lab_execution_authorized=true
   (false por defecto) y rechaza localhost y las conexiones locales;
   maintenance.yml exige además lab_maintenance_authorized=true. Son controles
   preventivos, no una frontera de seguridad absoluta.
5. **Ejecución autorizada.** Solo después se recopilan los facts de Linux y se
   aplican los módulos sobre los destinos seleccionados.
6. **Verificación.** Los playbooks de tests/ consultan el estado resultante;
   también conectan con los sistemas y requieren la misma autorización.

Las modificaciones posteriores a la regresión funcional histórica se refieren a
los archivos del conjunto profesional, no a todo el entorno operativo:
afectaron a .gitignore, a la documentación, incluidos comentarios de
requirements.txt, a la licencia y a los metadatos de autoría y licencia del
rol, sin alterar playbooks, tareas, handlers, plantillas ni inventarios. Las
pruebas remotas no se han repetido.

## Inicio seguro

### Requisitos

| Requisito | Validación local | Operación autorizada |
|---|---|---|
| Controlador tipo Unix; Python 3.12 o posterior, mínimo que declara ansible-core 2.20.5, con venv y pip | Sí | Sí |
| Dependencias de requirements.txt y ansible.windows de collections/requirements.yml | Sí | Sí |
| Cliente SSH, red hacia los destinos e inventario privado | No | Sí |
| Ubuntu, Fedora y Windows preparados manualmente | No | Sí |

Python 3.12 es el mínimo que declara ansible-core 2.20.5 en sus metadatos, no
una versión comprobada en este proyecto: el único entorno validado es macOS
ARM64 con Python 3.14.4, y otros sistemas, arquitecturas y versiones no se han
validado. Las validaciones locales no necesitan las máquinas virtuales
encendidas.

### Instalación básica

Desde la raíz del proyecto, en un entorno virtual propio, sin instalar paquetes
globalmente ni ejecutar pip con sudo:

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/ansible-galaxy collection install -r collections/requirements.yml -p .venv/collections
~~~

python3 representa el intérprete elegido, Python 3.12 o posterior. Conviene
mantener el nombre .venv: Git y el validador estático lo excluyen, y
validate_ansible.py busca allí la colección. Los comandos descargan paquetes
de los índices configurados, por defecto PyPI y Ansible Galaxy.
requirements.txt fija solo las cuatro dependencias directas y las transitivas
pueden variar, por lo que esta instalación no equivale a una reconstrucción
con hashes verificados.

### Validación local

~~~sh
.venv/bin/python -B scripts/validate_static.py
.venv/bin/python -B scripts/validate_ansible.py
~~~

El primero analiza los archivos sin crear procesos ni usar la red. El segundo
ejecuta --syntax-check y --list-hosts de los ocho playbooks con el inventario
de ejemplo, en un entorno temporal aislado, y localiza ansible.windows en
.venv/collections salvo que se indique otra ruta absoluta con --collections-path
o ANSIBLE_COLLECTIONS_PATH. Ninguno ejecuta tareas ni sustituye las pruebas
funcionales.

Los comandos de instalación están redactados para nuevos usuarios y no se han
ejecutado tal como están documentados. [docs/setup.md](docs/setup.md) detalla la
reconstrucción con versiones y hashes fijados, la verificación de
ansible.windows, la preparación de los sistemas administrados y los límites de
portabilidad.

## Validación y pruebas

| Comprobación | Resultado acreditado | Alcance |
|---|---|---|
| Validador estático | 156/156 controles; 19/19 archivos YAML | Línea base V12 (Parte 93); lee los archivos sin crear procesos ni usar la red |
| Validador de Ansible | 18/18 comprobaciones: validador estático, versión de Ansible y, en los 8 playbooks, --syntax-check y --list-hosts | Línea base V12 (Parte 93); inventario ficticio, sin conexión con los sistemas |
| Regresión funcional | 23 tareas de verificación satisfactorias: 9 en Ubuntu Server, 9 en Fedora Server y 5 en Windows 11 | Histórica, anterior a V9; sin fallos, destinos inaccesibles ni cambios |
| Reconstrucción del entorno | 18 dependencias Python con hashes verificados y ansible.windows 3.5.0 | Histórica; solo macOS ARM64 con Python 3.14.4 |

Los resultados de los validadores corresponden a la línea base V12, acreditada
durante la Parte 93 sin pruebas funcionales remotas, y no se extienden a
modificaciones posteriores, que requieren una nueva validación. En V15, el
validador estático registra 158 controles y los demás recuentos de la tabla no
cambian. Estas validaciones usan el inventario ficticio y no necesitan las
máquinas virtuales: --syntax-check no ejecuta tareas y --list-hosts no
comprueba la conectividad. Los 156 controles estáticos forman parte de una de
las 18 comprobaciones locales y no se suman a ellas.
[docs/evidence/README.md](docs/evidence/README.md) indexa los resúmenes
saneados de los resultados históricos y de las validaciones locales de V9 y
V12; los registros detallados originales se conservan de forma privada.

La regresión funcional, con tests/verify_linux.yml y tests/verify_windows.yml,
comprobó en Linux el servicio Apache, el propietario y los permisos de la
página, la respuesta HTTP y su contenido, y en Windows la carpeta y el SHA-256
del archivo de prueba. En Fedora, un fallo inicial de conectividad HTTP desde
el controlador se debió a la configuración del firewall y se resolvió con un
cambio autorizado, limitado al acceso necesario desde el controlador. Que esas
23 tareas no registraran cambios no demuestra la idempotencia de los playbooks
de configuración.

[docs/testing.md](docs/testing.md) detalla cada prueba, sus criterios de
aceptación y las pruebas pendientes.

## Inventario y seguridad

El inventario de ejemplo usa direcciones TEST-NET y un dominio .example, no
contiene credenciales y sirve solo para validar, no para operar. El inventario
operativo se gestiona fuera de este conjunto; en una copia de trabajo, su
ubicación prevista es inventories/local/, excluida de Git y del análisis
estático, y su preparación se describe en [docs/setup.md](docs/setup.md). Los
datos reales nunca deben añadirse al ejemplo.

SSH verifica la identidad del servidor. WinRM usa HTTPS, NTLM y validación del
certificado. La ejecución está deshabilitada por defecto mediante
lab_execution_authorized=false. Esta barrera reduce el riesgo de accidentes; no
sustituye la autorización del propietario y puede ser eludida si se altera la
ejecución.

Las credenciales se mantienen fuera del código: la documentación prevé
solicitarlas al ejecutar o cifrarlas con Ansible Vault en el inventario
privado. La elevación de privilegios se limita a los plays Linux, y el firewall
de los sistemas debe restringirse a los accesos necesarios. Las credenciales
históricas del original académico eran exclusivas del laboratorio y no se
reutilizan fuera de él, según su titular; su rotación no está acreditada, por
lo que deben rotarse antes de reutilizar, reactivar o exponer aquellos
sistemas. El índice y el historial de cualquier repositorio Git que aloje el
conjunto deben auditarse antes de publicar.
[docs/security.md](docs/security.md) detalla el modelo de confianza, los
controles y los riesgos pendientes.

## Escaparate interactivo

El [escaparate interactivo](https://jesuss-cl.github.io/ansible-multiplatform-lab/)
presenta el laboratorio en una página estática, pensada para una revisión
técnica rápida: arquitectura con los tres sistemas administrados, los seis
diagramas con ampliación, un explorador de los ocho playbooks, el flujo de
trabajo por etapas, los controles de seguridad, las evidencias y sus límites.

Es una demostración documental, no una consola operativa: no se conecta con
las máquinas administradas, no ejecuta Ansible ni otros comandos, no muestra
datos en tiempo real y no usa recursos externos, cookies ni almacenamiento
del navegador. Sus cifras proceden de la validación local y de la regresión
remota histórica, presentadas por separado y con su alcance.

Su código está en [docs/showcase](docs/showcase): tres archivos (`index.html`,
`styles.css` y `app.js`), sin dependencias ni compilación, que reutilizan los
SVG de `docs/assets/`. La publicación web está preparada para GitHub Pages, con
la carpeta `/docs` de la rama `main` como origen y sin flujos de trabajo
propios: `docs/index.html` dirige al escaparate y `docs/.nojekyll` evita que
Jekyll procese los archivos. Las cabeceras HTTP de esa publicación las define
GitHub; la página solo declara su política de seguridad de contenidos mediante
una etiqueta meta.

Para verlo en local puede servirse únicamente en la interfaz loopback, siempre
desde la raíz de una copia profesional limpia, sin inventarios privados,
archivos locales ni otros elementos ajenos al conjunto profesional:

~~~sh
python3 -m http.server 8000 --bind 127.0.0.1
~~~

Después se abre `http://127.0.0.1:8000/docs/showcase/index.html` y el
servidor se detiene con `Ctrl+C`. Ese servidor expone todo el directorio
desde el que se inicia y no es apto para producción. La página funciona en
local sin conexión a Internet, salvo los enlaces a los documentos, la licencia
y el repositorio, que se abren en GitHub. Abierto directamente desde el disco,
el contenido sigue siendo legible, aunque algunos navegadores pueden
restringir la hoja de estilos, el script o las imágenes en `file://`.

## Documentación

- [Arquitectura, alcance y diagramas](docs/architecture.md)
- [Instalación y requisitos](docs/setup.md)
- [Seguridad y secretos](docs/security.md)
- [Política de seguridad y notificación de vulnerabilidades](SECURITY.md)
- [Pruebas locales y operativas](docs/testing.md)
- [Diagnóstico de incidencias](docs/troubleshooting.md)
- [Decisiones y cambios controlados](docs/decisions.md)
- [Informe de fase 2](docs/phase2-report.md)
- [Preparación para publicación](docs/publication.md)
- [Rol Apache](roles/apache/README.md)
- [Índice de evidencias saneadas](docs/evidence/README.md)
- [Validación local: registro histórico y resumen de V9](docs/evidence/local-validation.txt)

## Dependencias y limitaciones

requirements.txt fija las cuatro dependencias directas, ansible-core 2.20.5,
pywinrm 0.5.0, PyYAML 6.0.3 y Jinja2 3.1.6, pero no las transitivas, y
collections/requirements.yml fija ansible.windows 3.5.0. La referencia completa
de 18 paquetes con hashes SHA-256 figura en [docs/setup.md](docs/setup.md) y
corresponde a los artefactos seleccionados en el entorno histórico macOS ARM64
con Python 3.14.4. Estas referencias no certifican el funcionamiento en los
invitados ni sustituyen una auditoría de vulnerabilidades.

Este conjunto no documenta las versiones exactas de Ubuntu Server, Fedora
Server y Windows 11 utilizadas ni sus fechas de fin de soporte. Antes de
autorizar operaciones o exponer servicios deben identificarse las versiones
reales y comprobarse que siguen dentro de su ciclo de soporte.

Limitaciones conocidas:

- No es un entorno de producción ni tiene integración continua.
- No se ha comprobado una reconstrucción integral de todos los sistemas desde
  cero ni el funcionamiento simultáneo de las cinco máquinas virtuales del
  proyecto académico.
- Las pruebas remotas no se han repetido tras las modificaciones no operativas
  posteriores de los archivos del conjunto profesional, ni sobre V9 ni sobre
  las líneas base posteriores, y la idempotencia universal no está demostrada.
- La reconstrucción estricta del entorno solo se ha verificado en macOS ARM64.
- No se ha demostrado la ausencia de vulnerabilidades en las dependencias.
- La página de demostración usa HTTP, no un servicio TLS de producción.
- Los diagramas se renderizaron localmente. En la Parte 96 se comprobó, con un
  navegador basado en Chromium, que GitHub muestra los SVG y los bloques
  Mermaid; no se han comprobado otros navegadores ni otros visores Markdown.
- Active Directory, GPO, WSUS y la administración de dominios quedan fuera del
  alcance.
- La rotación de las credenciales históricas no está acreditada, y el índice y
  el historial de cualquier repositorio Git requieren una auditoría propia.

## Autoría y licencia

Autor y titular: Jesús Cantos López. El proyecto se distribuye bajo la
licencia MIT; el texto completo, con su aviso de copyright, figura en
[LICENSE.md](LICENSE.md).

La licencia cubre el contenido original de este conjunto. Ansible,
ansible-core, la colección ansible.windows y las demás dependencias no forman
parte de él: se instalan por separado y conservan sus propias licencias. Los
archivos defaults/main.yml, meta/main.yml y vars/main.yml del rol apache
mantienen la cabecera `#SPDX-License-Identifier: MIT-0` que incluye la
plantilla de `ansible-galaxy role init`, como indicación de su origen; MIT-0
es una variante de MIT que no exige conservar el aviso de copyright.

**Transparencia.** El proyecto deriva del Trabajo de Fin de Grado de ASIR de
su autor y se ha profesionalizado mediante trabajo supervisado, con
asistencia de herramientas de inteligencia artificial, revisiones y
validaciones técnicas.

**Marcas.** Ansible, Ubuntu, Fedora, Windows, macOS, Apache, Parallels, GitHub
y los demás nombres de productos citados son marcas de sus respectivos
titulares. Este proyecto no está afiliado a ellos ni cuenta con su respaldo.
