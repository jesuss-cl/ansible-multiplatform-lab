# Arquitectura y alcance

## Propósito y alcance

Este documento describe la arquitectura del laboratorio: componentes,
relaciones, flujos de ejecución y verificación, límites de confianza,
decisiones y limitaciones. Complementa el [README](../README.md) y no incluye
comandos de instalación ni de operación.

Abarca el conjunto profesional de archivos y el entorno de la regresión
funcional histórica: un controlador macOS y tres sistemas administrados. El
inventario operativo, las credenciales y la configuración real de la red
quedan fuera del conjunto. Los seis diagramas son conceptuales, no planos de
red, trazas de Ansible ni capturas de tráfico. Cada uno se muestra como imagen
SVG renderizada a partir de su fuente Mermaid, que se conserva en un bloque
desplegable, y el texto de cada apartado mantiene la información esencial
aunque la plataforma de lectura no represente la imagen ni la fuente.
[Generación de los recursos visuales](#generación-de-los-recursos-visuales)
describe su origen y los límites de su comprobación.

## Estado histórico y validaciones

Las evidencias proceden de contextos distintos y no deben combinarse como si
correspondieran a un mismo momento:

| Contexto | Resultado | Alcance |
|---|---|---|
| Regresión funcional histórica | 23 tareas de verificación satisfactorias: 9 en Ubuntu Server, 9 en Fedora Server y 5 en Windows 11, sin fallos, destinos inaccesibles ni cambios | Anterior a V9; no repetida tras las modificaciones no operativas posteriores |
| Reconstrucción histórica del entorno Python | 18 dependencias con hashes verificados y ansible.windows 3.5.0 | macOS ARM64 con Python 3.14.4 |
| Comparación histórica de ansible.windows | 610 archivos, los 608 declarados en FILES.json y 2 de metadatos, y 321 directorios, sin discrepancias | Archivo de distribución y colección instalada |
| Validación local tras la revisión de la documentación de pruebas, seguridad y limitaciones | 39/39 archivos coincidentes; 146/146 controles estáticos; 19/19 YAML; 18/18 comprobaciones locales, con 8 de sintaxis y 8 de destinos; 18/18 dependencias Python verificadas por versión | Histórica; inventario ficticio, sin conexión con los sistemas |
| Revisión de la arquitectura recogida en este documento | Redactada leyendo el código, sin ejecutar validadores, playbooks ni conexiones; pendiente de validación local durante su redacción | Auditada y consolidada posteriormente en la línea base V8 |
| Validación local de la línea base V9, que incorporó el manual de diagnóstico durante la Parte 90 | 39/39 archivos coincidentes; 146/146 controles estáticos; 19/19 YAML; 18/18 comprobaciones locales, con 8 de sintaxis y 8 de destinos; 18/18 dependencias Python verificadas por versión | Histórica; inventario ficticio, sin conexión con los sistemas ni pruebas funcionales remotas |
| Validación local de la línea base V12, consolidada y certificada durante la Parte 93 | 49/49 archivos coincidentes; 21/21 directorios de referencia; 156/156 controles estáticos; 19/19 YAML; 18/18 comprobaciones locales, con 8 de sintaxis y 8 de destinos; 20/20 destinos locales del escaparate; 7/7 imágenes SVG | Inventario ficticio, sin conexión con los sistemas ni pruebas funcionales remotas |

En la validación posterior a la revisión de la documentación de pruebas,
seguridad y limitaciones, ambos validadores terminaron con código 0 y sin
salida de error; en las de V9 y V12, ambos terminaron con código 0. En todas,
los controles estáticos, 146 en las dos primeras y 156 en V12, forman parte de
una de las 18 comprobaciones y no se suman a ellas. La validación de V9 abarcó
los 39 archivos de esa línea base, y la de V12, sus 49 archivos, pero el
validador estático no analiza el contenido de los documentos Markdown y
ninguna validación local demuestra el funcionamiento remoto.

Las modificaciones posteriores a la regresión no alteraron playbooks, tareas,
handlers, plantillas ni inventarios, y en el rol solo cambiaron los metadatos
de autoría y licencia; las pruebas remotas no se han repetido.
[evidence/local-validation.txt](evidence/local-validation.txt) conserva el
registro saneado de una validación local histórica y, por separado, el
resumen estructurado de la validación de V9;
[evidence/README.md](evidence/README.md) describe la procedencia de cada
evidencia, y los registros detallados originales se conservan de forma
privada.

## Arquitectura física

El laboratorio histórico se ejecutó en un MacBook Air M2 con macOS sobre
ARM64, donde Parallels Desktop proporciona la virtualización. El controlador
de Ansible se ejecuta directamente en macOS, no en una máquina virtual, con
Python 3.14.4, ansible-core 2.20.5, pywinrm 0.5.0 y ansible.windows 3.5.0.

El proyecto académico comprende cinco máquinas virtuales: Ubuntu Desktop,
Ubuntu Server, Fedora Desktop, Fedora Server y Windows 11. La regresión
histórica abarcó solo los tres sistemas representados por el inventario de
ejemplo: Ubuntu Server, Fedora Server y Windows 11. Este conjunto no acredita
la administración de las versiones Desktop ni el funcionamiento simultáneo de
las cinco. Según la
documentación inicial del autor, el anfitrión tiene 8 GB de memoria y las cinco
máquinas suman 12 GB de asignación nominal, no de consumo simultáneo. Esta
revisión no ha comprobado esos valores; conviene operar una máquina cada vez.

### Diagrama 1. Arquitectura física

**Propósito.** Situar el controlador, el hipervisor y los invitados, y separar
los tres sistemas administrados de las dos máquinas fuera del alcance.

![Diagrama de arquitectura física: en el anfitrión macOS ARM64, el controlador Ansible se conecta por SSH con Ubuntu Server y Fedora Server y por WinRM HTTPS con Windows 11, alojados en Parallels Desktop; Ubuntu Desktop y Fedora Desktop quedan fuera del alcance](assets/diagrams/01-physical-architecture.svg)

<details>
<summary>Fuente Mermaid editable del diagrama 1</summary>

```mermaid
flowchart TB
    subgraph HOST["Anfitrión · MacBook Air M2 · macOS · ARM64"]
        CTL["Controlador Ansible en macOS, fuera de las VM"]
        subgraph HYP["Parallels Desktop · capa de virtualización"]
            subgraph ADM["Sistemas administrados en la regresión histórica"]
                US["Ubuntu Server"]
                FS["Fedora Server"]
                W11["Windows 11"]
            end
            subgraph ACA["VM académicas fuera del alcance"]
                UD["Ubuntu Desktop"]
                FD["Fedora Desktop"]
            end
        end
    end
    CTL -->|"SSH"| US
    CTL -->|"SSH"| FS
    CTL -->|"WinRM HTTPS"| W11
    classDef fuera stroke-dasharray: 5 5
    class UD,FD fuera
```

</details>

**Interpretación.** El anfitrión ejecuta el controlador y el hipervisor, que
aloja las cinco máquinas. Las flechas son conexiones de administración: SSH
con los servidores Linux y WinRM sobre HTTPS con Windows 11. Las máquinas
Desktop forman un grupo aparte, sin conexiones.

**Límites y supuestos.** El modo de red de Parallels no se ha inspeccionado: el
diagrama no presupone NAT, puente ni otra topología. Tampoco presenta el
hipervisor como intermediario de SSH o WinRM, ya que Ansible se conecta con la
dirección de cada invitado y no administra Parallels Desktop. No indica que las
cinco máquinas se ejecutaran a la vez.

## Arquitectura lógica

Ansible sigue un modelo push desde un único controlador, sin servidor central
ni modelo cliente-agente. El operador autorizado inicia cada operación en el
controlador, donde ansible-core se ejecuta en un entorno Python aislado.
ansible.cfg, el inventario y sus group_vars determinan destinos y conexiones;
los playbooks combinan tareas, la guarda compartida y el rol apache, y los
módulos de ansible.builtin y ansible.windows realizan las operaciones.

| Actividad | Dónde se ejecuta |
|---|---|
| Lectura de configuración, inventario, variables y playbooks, con sus imports | Controlador |
| Aserciones, incluida la guarda | Controlador |
| Plantilla Jinja2 | Se genera en el controlador y se escribe en el destino |
| Facts, paquetes, servicios y archivos en Linux | Destino, con su Python mediante SSH y sudo si el play lo indica |
| Carpeta, archivo y consultas en Windows | Destino, con PowerShell mediante WinRM sobre HTTPS |
| Consulta HTTP de verify_linux.yml | Controlador, delegada en localhost y sin elevación |
| Validadores | Controlador, sin conexión con los sistemas |

Ansible no requiere agentes propios permanentes, pero los destinos necesitan
servicios previos: en Linux, SSH, Python cuando los módulos lo requieren, una
cuenta autorizada, sudo y repositorios accesibles; en Windows, PowerShell, un
listener WinRM HTTPS con certificado de confianza y una cuenta autorizada. El
controlador necesita un cliente SSH, pywinrm y ansible.windows. Según el
módulo y el tipo de conexión, Ansible puede transferir o ejecutar código
temporal en el destino, pero no todas las tareas se ejecutan en él ni todos
los módulos se transfieren igual.

### Diagrama 2. Arquitectura lógica

**Propósito.** Relacionar entradas, motor, componentes reutilizables,
validación local, transporte, sistemas administrados y resultados.

![Diagrama de arquitectura lógica: el operador ejecuta los validadores, que analizan las entradas sin conectar, e inicia las operaciones; ansible-core combina entradas y componentes, alcanza Linux por SSH y Windows 11 por WinRM HTTPS y produce una salida revisada y saneada](assets/diagrams/02-logical-architecture.svg)

<details>
<summary>Fuente Mermaid editable del diagrama 2</summary>

```mermaid
flowchart TB
    OPR["Operador autorizado"]
    subgraph ENT["Entradas de configuración"]
        CFG["ansible.cfg"]
        INV["Inventario y group_vars"]
        PBK["Playbooks"]
    end
    subgraph VAL["Validación local"]
        VLD["validate_static.py y validate_ansible.py"]
    end
    subgraph MOT["Motor de automatización en el controlador"]
        ANS["ansible-core en un entorno Python aislado"]
    end
    subgraph COM["Componentes reutilizables"]
        ROL["Rol apache con handlers y plantilla Jinja2"]
        GRD["Tarea compartida de autorización"]
        MOD["Módulos ansible.builtin y ansible.windows"]
    end
    subgraph TRA["Transporte remoto"]
        SSH["SSH"]
        WRM["WinRM HTTPS mediante pywinrm"]
    end
    subgraph SIS["Sistemas administrados"]
        LNX["Ubuntu Server y Fedora Server"]
        WIN["Windows 11"]
    end
    subgraph RES["Resultados"]
        SAL["Salida revisada y evidencias saneadas"]
    end
    OPR -->|"ejecuta manualmente"| VLD
    OPR -->|"inicia operaciones autorizadas"| ANS
    VLD -.->|"analiza sin conectar"| ENT
    ENT --> ANS
    COM --> ANS
    ANS --> SSH
    ANS --> WRM
    SSH --> LNX
    WRM --> WIN
    ANS --> SAL
```

</details>

**Interpretación.** El operador ejecuta manualmente los validadores y, por
separado, inicia las operaciones autorizadas. ansible-core combina entradas y
componentes y alcanza Linux por SSH y Windows por WinRM sobre HTTPS. La flecha
discontinua es un análisis local sin conexión; la salida solo se conserva como
evidencia tras revisarse y sanearse.

**Límites.** Vista lógica: no muestra el orden de ejecución, el inventario
privado, las credenciales ni la consulta HTTP de verificación. Los playbooks
no exigen ejecutar antes los validadores.

## Controlador y dependencias

El entorno Python aislado contiene ansible-core, Jinja2 3.1.6, PyYAML 6.0.3,
pywinrm y ansible.windows. requirements.txt fija las cuatro dependencias Python
directas, no las transitivas, y la referencia de 18 paquetes con SHA-256 de
[setup.md](setup.md) solo corresponde a macOS ARM64 con Python 3.14.4, la
única revisión probada. validate_ansible.py comprueba la identidad y la
versión de ansible.windows.

La guía propone .venv, excluido de Git y del análisis estático; el entorno
histórico se gestionó fuera del conjunto profesional. El known_hosts de SSH
pertenece al controlador, fuera del proyecto. El controlador no es un destino
gestionado: no figura en el inventario, y la
guarda rechaza localhost y las conexiones locales. Windows no se admite como
controlador nativo.

## Inventario y variables

inventories/example/hosts.yml organiza los destinos en grupos: all contiene
linux y windows, y linux contiene ubuntu y fedora. Un alias pertenece a su
grupo y a todos los que lo contienen.

| Alias | Grupos | Dirección ficticia | Variables de grupo |
|---|---|---|---|
| ubuntu_server | ubuntu, linux, all | 192.0.2.10 | all.yml y linux.yml |
| fedora_server | fedora, linux, all | 192.0.2.11 | all.yml y linux.yml |
| win11 | windows, all | win11.lab.example | all.yml y windows.yml |

Las direcciones pertenecen al rango TEST-NET y al dominio reservado .example:
sirven para validar, no para operar. En group_vars/, all.yml fija
lab_execution_authorized en false; linux.yml define SSH, un usuario genérico y
sudo; windows.yml, WinRM sobre HTTPS en el puerto 5986, un usuario genérico,
NTLM, validación del certificado y become desactivado. Aparte de ansible_host,
no hay variables de host ni archivos para ubuntu o fedora, y
lab_maintenance_authorized no se define, por lo que se considera falsa.

ansible.cfg selecciona por defecto el inventario de ejemplo, de modo que sin
inventario explícito solo hay destinos ficticios; también fija roles_path,
mantiene la verificación de host keys y descubre el intérprete Python remoto.
Se aplica al ejecutar desde la raíz del proyecto o cuando ANSIBLE_CONFIG
apunta a él.

El inventario operativo se gestiona fuera del conjunto; en una copia de
trabajo, su ubicación prevista es inventories/local/, excluida de Git y del
análisis estático. Como Ansible carga las variables de grupo situadas junto al
inventario seleccionado, el privado se prepara como copia del ejemplo con los
datos reales, según [setup.md](setup.md).

### Diagrama 3. Organización lógica del inventario de ejemplo

**Propósito.** Mostrar la jerarquía de grupos, los alias y el archivo de
variables de cada grupo.

![Diagrama del inventario de ejemplo: all contiene linux y windows; linux contiene ubuntu y fedora, con ubuntu_server y fedora_server; windows contiene win11; cada archivo de group_vars aporta variables a su grupo](assets/diagrams/03-inventory.svg)

<details>
<summary>Fuente Mermaid editable del diagrama 3</summary>

```mermaid
flowchart TB
    ALL["Grupo all"]
    LNX["Grupo linux"]
    WIN["Grupo windows"]
    UBU["Grupo ubuntu"]
    FED["Grupo fedora"]
    HUS["ubuntu_server · 192.0.2.10"]
    HFS["fedora_server · 192.0.2.11"]
    HWN["win11 · win11.lab.example"]
    VALL["group_vars/all.yml"]
    VLNX["group_vars/linux.yml"]
    VWIN["group_vars/windows.yml"]
    ALL --> LNX
    ALL --> WIN
    LNX --> UBU
    LNX --> FED
    UBU --> HUS
    FED --> HFS
    WIN --> HWN
    VALL -.->|"variables"| ALL
    VLNX -.->|"variables"| LNX
    VWIN -.->|"variables"| WIN
```

</details>

**Interpretación.** Las flechas continuas indican pertenencia; las
discontinuas asocian cada archivo de variables a su grupo, cuyos valores
alcanzan a todos los alias que contiene.

**Límites.** Es una organización lógica, no una topología de red: los grupos
no son VLAN, subredes, zonas de seguridad ni dominios de Windows. Las
direcciones son ficticias, y el inventario privado no se muestra.

## Transportes y comunicaciones

| Flujo | Destino | Protocolo | Condiciones |
|---|---|---|---|
| A. Administración Linux | Ubuntu Server y Fedora Server | SSH | Host key verificada, cuenta autorizada y sudo cuando el play lo indica |
| B. Administración Windows | Windows 11 | WinRM sobre HTTPS, TCP 5986 | NTLM, certificado válido para ansible_host y validado, cuenta autorizada y sin become |
| C. Verificación web | Ubuntu Server y Fedora Server | HTTP | Solo en verify_linux.yml; sin proxy, sin seguir redirecciones y sin elevación |

Los tres flujos parten del controlador. A y B son transportes de
administración. C es una comprobación funcional: la tarea uri de
verify_linux.yml, delegada en el controlador, consulta la página en la
dirección ansible_host de cada servidor, sin que el controlador pase a ser un
destino gestionado. La página se sirve por HTTP, sin TLS.

Los playbooks no gestionan SSH, certificados, WinRM ni el firewall: su
preparación manual figura en [setup.md](setup.md), y la protección de WinRM y
NTLM, en [security.md](security.md). La administración debe limitarse a la red
del laboratorio, sin exponer WinRM a Internet. En la regresión histórica, el
firewall de Fedora Server bloqueó inicialmente la consulta HTTP; lo resolvió
un cambio autorizado y limitado, ajeno al código.

## Orquestación de playbooks

| Archivo | Destino | Papel |
|---|---|---|
| playbooks/primer_playbook.yml | ubuntu | Utilidades base con APT |
| playbooks/playbook_multiplataforma.yaml | linux | htop con APT o DNF |
| playbooks/playbook_con_rol.yaml | linux | Apache mediante el rol |
| playbooks/windows_setup.yml | windows | Carpeta y archivo |
| playbooks/site.yml | ubuntu, linux, linux, windows | Orquestación |
| playbooks/maintenance.yml | ubuntu | Actualización general |
| tests/verify_linux.yml | linux | Verificación de Apache |
| tests/verify_windows.yml | windows | Verificación de Windows |

site.yml no contiene plays propios: importa primer_playbook.yml,
playbook_multiplataforma.yaml, playbook_con_rol.yaml y windows_setup.yml, en
ese orden. Los ocho archivos contienen siete plays distintos, y sus listados
de destinos suman 11 porque site.yml repite los cuatro importados.
playbooks/tasks/authorize.yml es un archivo de tareas, no un noveno playbook.

Los imports son estáticos: se resuelven al cargar el playbook, y cada play
importado conserva sus destinos, su guarda y su elevación. Los fallos pueden
excluir al destino afectado; el comportamiento depende del tipo de fallo y
de las opciones de ejecución.

maintenance.yml queda fuera de site.yml, como comprueba el validador estático;
exige además lab_maintenance_authorized, renueva siempre la caché APT y aplica
upgrade: dist, sin reiniciar. Los playbooks de tests/ son independientes de
site.yml: verificar después de configurar es una recomendación operativa, no
una relación impuesta por el código.

### Diagrama 4. Orquestación de playbooks

**Propósito.** Separar las relaciones impuestas por el código de las
recomendaciones operativas.

![Diagrama de orquestación: site.yml importa en orden cuatro playbooks y el tercero aplica el rol apache; los plays importados, maintenance.yml y las verificaciones importan primero la guarda authorize.yml; verificar tras configurar es una recomendación](assets/diagrams/04-orchestration.svg)

<details>
<summary>Fuente Mermaid editable del diagrama 4</summary>

```mermaid
flowchart TB
    SITE["playbooks/site.yml · sin plays propios"]
    subgraph IMP["Importados por site.yml, en este orden"]
        P1["1 · primer_playbook.yml · ubuntu"]
        P2["2 · playbook_multiplataforma.yaml · linux"]
        P3["3 · playbook_con_rol.yaml · linux"]
        P4["4 · windows_setup.yml · windows"]
    end
    ROL["roles/apache"]
    MANT["playbooks/maintenance.yml · ubuntu · autorización adicional"]
    subgraph VER["Verificaciones independientes"]
        VL["tests/verify_linux.yml · linux"]
        VW["tests/verify_windows.yml · windows"]
    end
    GRD["playbooks/tasks/authorize.yml · guarda común"]
    SITE -->|"importa"| P1
    SITE -->|"importa"| P2
    SITE -->|"importa"| P3
    SITE -->|"importa"| P4
    P3 -->|"aplica el rol"| ROL
    IMP -->|"cada play la importa primero"| GRD
    MANT -->|"la importa primero"| GRD
    VER -->|"cada play la importa primero"| GRD
    IMP -.->|"recomendación operativa"| VER
```

</details>

**Interpretación.** Las flechas continuas son relaciones del código: imports
de site.yml en el orden numerado, aplicación del rol y guarda como primera
tarea previa de cada play. La discontinua es la recomendación de verificar
después de configurar.

**Límites.** No muestra tareas, handlers ni el comportamiento ante fallos. El
orden entre site.yml, el mantenimiento y las verificaciones depende del
operador.

## Arquitectura del rol Apache

| Archivo | Contenido |
|---|---|
| defaults/main.yml | apache_page_title, apache_page_heading y apache_cache_valid_time (3600 s), con la menor precedencia |
| vars/main.yml | Sin variables: la cabecera de licencia MIT-0 de la plantilla de ansible-galaxy role init y un comentario |
| tasks/main.yml | Aserción de distribución y tres pares de tareas, para Ubuntu y Fedora: paquete, servicio y página |
| handlers/main.yml | Reinicio de apache2 o httpd según la distribución |
| templates/index.html.j2 | HTML en UTF-8 con título, encabezado, hostname y distribución escapados |
| meta/main.yml | Metadatos con autoría y licencia MIT, Ansible 2.20 como mínimo y sin dependencias de otros roles |
| README.md | Documentación del rol |

La aserción inicial rechaza distribuciones distintas de Ubuntu y Fedora, y
cada tarea se condiciona con los facts que playbook_con_rol.yaml recopila tras
la guarda. Ubuntu usa apt y apache2, con la caché renovada solo si supera
apache_cache_valid_time; Fedora, dnf y httpd. El servicio queda iniciado y
habilitado. El rol no incorpora una guarda propia.

La plantilla se procesa en el controlador y el resultado se escribe en
/var/www/html/index.html con root:root y modo 0644. Si la tarea registra un
cambio, notifica el handler de su distribución, que Ansible ejecuta en el
punto de ejecución de handlers, normalmente tras las tareas del play si no
hay fallos que lo impidan. El reinicio, heredado del TFG, se mantiene por
diseño, aunque una página estática no lo requiera
necesariamente. El rol sobrescribe la página y no gestiona TLS, virtual hosts,
puertos ni firewall.

## Flujo de ejecución y autorización

1. Preparación del controlador y de los destinos.
2. Validación estática con validate_static.py.
3. Comprobaciones de sintaxis y destinos con validate_ansible.py.
4. Selección explícita del inventario privado y de destinos acotados.
5. Autorización del propietario, con alcance definido y, si hay cambios, una
   copia o instantánea recuperable.
6. Inicio de la ejecución con la habilitación de esa operación.
7. Guarda preventiva, primera tarea previa de cada play.
8. Recopilación de facts en los plays Linux, después de la guarda.
9. Tareas que declaran el estado deseado.
10. Handlers, solo si una tarea notificó un cambio.
11. Verificación funcional separada, con la misma guarda.
12. Revisión, saneamiento y conservación de las evidencias.

Las etapas 7 a 10 corresponden al código, cuando proceden; las demás dependen
del operador y del propietario, y las etapas 2 y 3 son manuales, sin
integración continua. En maintenance.yml, una segunda aserción exige la
aprobación del mantenimiento; el plan de recuperación que debe acompañarla no
lo comprueba el código. La guarda reduce las ejecuciones accidentales, pero no
autentica al operador ni es una frontera de seguridad absoluta: puede eludirse
omitiendo tareas, con comandos ad hoc, con otros playbooks o modificando el
código. El orden real entre conexión, tareas locales, guarda y tareas remotas
depende de Ansible y del tipo de operación.

### Diagrama 5. Secuencia conceptual de una operación Linux

**Propósito.** Representar, para un sistema Linux, la secuencia desde la
validación local hasta las evidencias, incluido el rechazo sin autorización.

![Diagrama de secuencia de una operación Linux: validación local, autorización y ejecución; la guarda detiene la operación sin habilitación o da paso a SSH, facts, tareas y handler ante cambios; la verificación separada repite la guarda](assets/diagrams/05-execution-sequence.svg)

<details>
<summary>Fuente Mermaid editable del diagrama 5</summary>

```mermaid
sequenceDiagram
    participant OP as Operador
    participant CT as Controlador
    participant SL as Sistema administrado (Linux)
    Note over OP,SL: Flujo conceptual, no una traza de Ansible ni una captura de tráfico
    Note over CT,SL: Requisito previo, controlador y destino ya preparados
    OP->>CT: Ejecuta los validadores locales con el inventario ficticio
    CT-->>OP: Resultado del análisis estático, la sintaxis y los destinos
    Note over OP: Obtiene la autorización del propietario y define el alcance
    OP->>CT: Selecciona el inventario privado y acota los destinos
    OP->>CT: Inicia el playbook con la habilitación de esa operación
    CT->>CT: Evalúa la guarda de autorización
    alt Falta la habilitación o el destino no está permitido
        CT-->>OP: Detiene la operación antes de recopilar facts
    else Habilitación presente
        CT->>SL: Conecta por SSH con la host key verificada
        CT->>SL: Recopila los facts
        SL-->>CT: Facts del sistema
        CT->>SL: Aplica las tareas según la distribución
        SL-->>CT: Resultado de cada tarea
        opt Alguna tarea notificó un cambio
            CT->>SL: Ejecuta el handler que reinicia Apache
        end
        CT-->>OP: Resumen de la ejecución
    end
    opt Verificación separada con autorización propia
        OP->>CT: Inicia la verificación funcional
        CT->>CT: Evalúa de nuevo la guarda
        alt Guarda rechazada
            CT-->>OP: Detiene la verificación
        else Guarda satisfecha
            CT->>SL: Consulta facts, servicio y página por SSH
            CT->>SL: Consulta HTTP desde el controlador
            SL-->>CT: Respuesta HTTP
            CT-->>OP: Resultado de la verificación
        end
    end
    Note over OP: Revisa y sanea la salida antes de conservarla
```

</details>

**Interpretación.** Los validadores no contactan con el sistema, y la
autorización del propietario ocurre fuera del código. Sin habilitación, la
guarda detiene la operación antes de los facts; con ella, siguen la conexión
SSH con identidad verificada, los facts, las tareas y, solo ante un cambio
notificado, el handler. La verificación es una ejecución separada que
requiere autorización y se detiene si su propia guarda la rechaza.

**Límites.** Es un flujo conceptual: omite la elevación, la transferencia de
módulos, el paralelismo, el momento exacto de la conexión y los eventos
internos. En Windows, el flujo usa WinRM sobre HTTPS, sin facts ni handlers.

## Validación y verificación

validate_static.py analiza los archivos sin crear procesos, usar la red ni
escribir, con controles heurísticos de datos sensibles. validate_ansible.py lo
ejecuta, consulta la versión de Ansible y analiza la sintaxis y los destinos
de los ocho playbooks: 18 comprobaciones, superadas en la validación local de
V12 y, antes, en la de V9. Ninguno necesita las máquinas virtuales ni verifica
conectividad, servicios o idempotencia, y el HOME y el directorio temporal
aislados de validate_ansible.py no son un sandbox de seguridad del sistema
operativo.

Las verificaciones de tests/ consultan el estado sin modificar la
configuración, pero conectan con los sistemas, usan elevación en Linux y
requieren la misma autorización que una operación. Que las 23 tareas de la
regresión no registraran cambios no demuestra la idempotencia de los playbooks
de configuración. [testing.md](testing.md) detalla los criterios.

## Límites de confianza

- Controlador: equipo de confianza del operador; el modelo no lo protege si
  está comprometido.
- Operador autorizado: actúa con la autorización del propietario y un alcance
  definido.
- Sistemas administrados: preparados manualmente; su acceso remoto debe
  limitarse a la red de administración.
- Identidades: host keys SSH verificadas por un canal independiente y
  certificado WinRM validado.
- Inventario ficticio: público; sirve para validar, no para operar.
- Inventario operativo privado: fuera del conjunto, con permisos restrictivos.
- Credenciales: solicitadas al ejecutar o cifradas con Ansible Vault, con su
  contraseña fuera del proyecto; nunca en texto claro en archivos
  versionables.
- Exclusiones Git: no son una frontera de seguridad; no protegen archivos ya
  indexados ni limpian el historial.
- Evidencias internas: solo se incorporan tras revisarse y sanearse.
- Revisión previa a la publicación: auditoría de secretos, índice e
  historial, coherencia de la licencia y autorización explícita.

El original académico y sus copias privadas, fuera del conjunto, pueden
contener credenciales históricas. Según su titular, eran exclusivas del
laboratorio y no se reutilizan fuera de él; su rotación no está acreditada,
por lo que deben rotarse antes de reutilizar, reactivar o exponer aquellos
sistemas. [security.md](security.md) detalla los controles.

### Diagrama 6. Límites de confianza

**Propósito.** Delimitar las zonas de confianza y sus relaciones autorizadas.

![Diagrama de límites de confianza con cinco zonas: conjunto publicable, entorno privado del operador, controlador, sistemas administrados y evidencias; los registros solo pasan a la documentación tras saneamiento y la publicación exige auditoría y autorización](assets/diagrams/06-trust-boundaries.svg)

<details>
<summary>Fuente Mermaid editable del diagrama 6</summary>

```mermaid
flowchart TB
    subgraph ZA["A · Conjunto profesional potencialmente publicable"]
        COD["Código, configuración e inventario ficticio"]
        DOC["Documentación y evidencias saneadas"]
    end
    subgraph ZB["B · Entorno privado del operador"]
        OPR["Operador autorizado"]
        PRV["Inventario operativo privado"]
        SEC["Credenciales, claves y contraseña de Vault"]
        ORI["Original académico y copias privadas"]
    end
    subgraph ZC["C · Controlador de automatización"]
        ANS["Ansible, ansible.windows y validadores"]
    end
    subgraph ZD["D · Sistemas administrados"]
        LNX["Ubuntu Server y Fedora Server"]
        WIN["Windows 11"]
    end
    subgraph ZE["E · Evidencias y revisión previa a la publicación"]
        RIN["Registros internos de ejecución"]
        AUD["Auditoría previa a la publicación"]
        PUB["Repositorio público · GitHub"]
    end
    OPR -->|"inicia operaciones autorizadas"| ANS
    PRV -->|"selección explícita al ejecutar"| ANS
    SEC -->|"aportadas al ejecutar"| ANS
    COD -->|"código y configuración"| ANS
    ANS -->|"SSH con host key verificada"| LNX
    ANS -->|"WinRM HTTPS con certificado validado"| WIN
    ANS -->|"salida de cada operación"| RIN
    RIN -.->|"solo tras revisión y saneamiento"| DOC
    ZA -.->|"revisión del conjunto final"| AUD
    AUD -.->|"solo con autorización explícita"| PUB
```

</details>

**Interpretación.** Las flechas continuas son relaciones autorizadas durante
una operación; las discontinuas, flujos sujetos a revisión o autorización
humana. Inventario y credenciales llegan al controlador solo al ejecutar, y
ninguna flecha lleva secretos ni datos operativos al conjunto publicable, al
que la salida solo llega como evidencia saneada. El nodo «Repositorio público ·
GitHub» es el repositorio del proyecto, publicado por primera vez el 16 de
diciembre de 2026. Las flechas que conducen a él se aplican a cada
publicación: auditoría previa del conjunto final y autorización explícita.

**Límites.** Son límites conceptuales, no garantías de aislamiento físico:
varias zonas pueden compartir equipo y su separación depende de
procedimientos, permisos y revisiones. No representa la red, el firewall ni la
protección del anfitrión.

## Decisiones arquitectónicas

Cuando ningún documento registra la justificación de una decisión, la
justificación y las contrapartidas de la tabla son una interpretación
arquitectónica de esta revisión.

| Decisión | Origen | Justificación | Contrapartidas |
|---|---|---|---|
| Ansible | Premisa del TFG | Estado deseado en YAML, sin agentes propios y para Linux y Windows | Destinos preparados de antemano; las desviaciones solo se corrigen al volver a ejecutar |
| Controlador único en macOS | Origen académico | Un punto de ejecución, sin servidores | Punto único de fallo y de compromiso |
| Virtualización local con Parallels | Proyecto académico | Laboratorio aislado y económico | Recursos compartidos y resultados no extrapolables |
| Inventario YAML de ejemplo | decisions.md | Grupos unificados y sin datos privados | Estático y mantenido a mano |
| Grupos y variables de grupo | Interpretación, con ajustes en decisions.md | Parámetros por plataforma y plays por grupo | Un alias mal agrupado recibe operaciones ajenas |
| Rol Apache multiplataforma | TFG, con correcciones en decisions.md | Una unidad reutilizable para dos distribuciones | Tareas duplicadas y reinicio conservado |
| Mantenimiento separado | decisions.md | Evita actualizaciones generales al configurar | No idempotente en términos absolutos ni gestiona reinicios |
| Validación local previa | Informe de fase 2 | Detecta errores sin encender las máquinas | Manual y sin prueba del funcionamiento remoto |
| WinRM HTTPS con NTLM | security.md | Transporte cifrado e identidad validada sin dominio | Gestión de certificados y limitaciones frente a Kerberos |
| Dependencias fijadas | Requisitos, decisions.md y setup.md | Entorno reproducible | Transitivas sin fijar, referencia solo para macOS ARM64 y vulnerabilidades sin auditar |
| Separación profesional y operativa | README y security.md | Revisar el código sin datos reales | Exige disciplina y auditoría previa a publicar |

## Limitaciones y evolución futura

- No es un entorno de producción.
- No se ha comprobado una reconstrucción integral desde cero ni el
  funcionamiento simultáneo de las cinco máquinas virtuales.
- La regresión funcional es histórica y no se ha repetido sobre V9 ni sobre
  las líneas base posteriores; la idempotencia universal no está demostrada.
- La reconstrucción estricta solo se ha verificado en macOS ARM64 con Python
  3.14.4.
- No hay integración continua ni se ha demostrado la ausencia de
  vulnerabilidades en las dependencias.
- El aprovisionamiento y la preparación del acceso remoto no están
  automatizados.
- Active Directory, GPO, WSUS y la administración de dominios quedan fuera del
  alcance.
- Riesgos asociados a la publicación: la rotación de las credenciales
  históricas no está acreditada, y el índice y el historial del repositorio
  público deben auditarse de nuevo antes de cada publicación.
- No se documentan el modo de red ni las versiones exactas de los invitados.
- Los seis diagramas se analizaron y renderizaron localmente con Mermaid CLI.
  Su visualización en GitHub solo se ha comprobado con un navegador basado en
  Chromium, y no se ha comprobado en otras plataformas de lectura.

La ausencia de evidencias de una operación no demuestra que no se haya
realizado; solo indica que este conjunto no la acredita.

Evolución posible, sin compromiso: validar cada modificación posterior a V12,
repetir la regresión con una aplicación repetida, añadir integración continua
y auditoría de dependencias, revisar el reinicio de Apache, documentar
invitados y red, y decidir si se incorporan nuevos extractos saneados de los
registros privados. Documentarlo no lo implementa ni cierra ninguna deuda
técnica.

## Generación de los recursos visuales

Las seis imágenes SVG de docs/assets/diagrams se generaron localmente a partir
de los seis bloques Mermaid de este documento. Se usaron Mermaid CLI 12.2.0 y
Mermaid 12.4.1, sobre Node.js 24.21.0, con Google Chrome 158.0.8127.108
controlado por Puppeteer 25.19.0. La configuración de renderizado empleó
etiquetas SVG sin HTML incrustado, el nivel de seguridad strict de Mermaid y un
tema claro con texto oscuro y acentos azules. Los SVG de los diagramas 1 a 5 se incorporan tal como se
generaron, sin editarlos ni optimizarlos, y su SHA-256 coincide con el
registrado durante el renderizado. En el diagrama 6 se actualizó después la
etiqueta del repositorio público, a la vez en la fuente Mermaid y en el texto
del SVG y sin volver a renderizarlo: las zonas, las relaciones, los colores y
la geometría no cambian. Una prueba negativa confirmó que el analizador rechaza
una fuente Mermaid inválida.

Estas comprobaciones acreditan el análisis sintáctico y el renderizado local
de las fuentes. Un análisis XML preliminar no encontró scripts, manejadores de
eventos, foreignObject, referencias externas ni URI de datos, y la hoja de
estilos que genera Mermaid incluye reglas de animación genéricas que ningún
elemento utiliza. Nada de ello constituye una certificación de seguridad. La
visualización en GitHub se comprobó aparte, durante la Parte 96 y con un
navegador basado en Chromium: los seis SVG y los seis bloques Mermaid se
mostraron sin errores. No se han comprobado otros navegadores ni otras
plataformas. Para los diagramas 2, 3 y 4 se repitió el renderizado local
con flowchart.wrappingWidth de 340, sin modificar las fuentes, para evitar
dividir nombres de archivo y dominios de ejemplo a mitad de palabra. La
inspección de las imágenes PNG confirmó la mejora de esas etiquetas.
Los diagramas más anchos y el de secuencia pueden requerir ampliación para
leer el texto; algunas conexiones atraviesan títulos o etiquetas de grupo.
El texto de cada apartado conserva los nombres completos y su interpretación.

Mermaid CLI, Mermaid, Node.js, Puppeteer y Chrome solo se usaron para generar
la documentación: no son dependencias del laboratorio, no figuran en
requirements.txt y su entorno de renderizado se mantiene fuera de este
conjunto. La validación local de Ansible es independiente de estas
comprobaciones y no analiza la sintaxis Mermaid ni la representación de los
diagramas.

## Referencias documentales

- [README](../README.md)
- [Instalación](setup.md)
- [Pruebas](testing.md)
- [Seguridad](security.md)
- [Decisiones de fase 2](decisions.md)
- [Diagnóstico](troubleshooting.md)
- [Publicación](publication.md)
- [Informe de fase 2](phase2-report.md)
- [Rol Apache](../roles/apache/README.md)
- [Índice de evidencias](evidence/README.md)
- [Validación local: registro histórico y resumen de V9](evidence/local-validation.txt)
