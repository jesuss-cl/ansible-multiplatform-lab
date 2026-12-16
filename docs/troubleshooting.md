# Manual de validaciones, diagnóstico y recuperación

Guía operativa (runbook) del laboratorio Ansible Multiplatform Lab. Está dirigida
al administrador que debe distinguir un fallo local de un fallo de transporte o
estado remoto, conservar las evidencias y recuperar el servicio sin debilitar
los controles de seguridad. Complementa el [README](../README.md), la
[arquitectura](architecture.md), la [instalación](setup.md), las
[pruebas](testing.md) y la [seguridad](security.md).

## 1. Alcance, estado y reglas de intervención

El controlador histórico es macOS ARM64 con Python 3.14.4, ansible-core 2.20.5,
pywinrm 0.5.0, PyYAML 6.0.3, Jinja2 3.1.6 y ansible.windows 3.5.0. Los destinos
de la regresión histórica fueron Ubuntu Server, Fedora Server y Windows 11.
No se acredita aquí la instalación desde cero de los invitados, su operación
simultánea con todas las VM académicas, ni el soporte de otras plataformas.

La línea base previa a este manual y la línea base V9, que lo incorporó,
superaron 146 controles estáticos sobre 39 archivos profesionales, 19 YAML y
18 comprobaciones locales de Ansible, sin pruebas funcionales remotas. La
línea base V12, con 49 archivos, superó 156 controles estáticos, 19 YAML y 18
comprobaciones locales, también sin pruebas remotas. La regresión remota
histórica registró 23 tareas satisfactorias (9, 9 y 5 respectivamente); no se
ha repetido tras las modificaciones documentales.
Este manual propone procedimientos de diagnóstico, no nuevos resultados de
pruebas. Sus ejemplos de comandos no constituyen una ejecución acreditada.

| Clase | Operación | Condición |
|---|---|---|
| L | Inspección local de archivos autorizados y validación con inventario ficticio | Entorno de confianza; sin contacto con destinos |
| R | Consulta remota, incluida la verificación de tests/ | Autorización operativa independiente, identidad y destino revisados |
| C | Cambio de configuración, instalación, reparación o restauración | Autorización específica, respaldo y plan de recuperación |
| P | Publicación de información | Revisión de secretos, contenido e índice Git y aprobación expresa |

Estas clases describen el impacto y no son permisos implementados por Ansible.
Una consulta puede dejar registros, crear una sesión o actualizar metadatos en
el sistema consultado. El permiso de diagnóstico no autoriza cambios ni difusión.
No se utilizará el inventario de ejemplo para contactar con sistemas reales.
No se deshabilitarán TLS, la comprobación SSH de huellas, el firewall ni SELinux
para conseguir un resultado satisfactorio. Toda publicación sigue la clase P.

## 2. Método de diagnóstico y criterios de parada

1. Registrar el síntoma exacto, operación solicitada, alcance, hora, versiones,
   última línea base acreditada y cambios recientes. Conservar el primer error.
2. Clasificar: integridad/almacenamiento, controlador, resolución local de
   Ansible, inventario/guardas, transporte/identidad, privilegios o estado remoto.
3. Comprobar primero las condiciones locales de menor impacto. Distinguir
   hipótesis de hechos; un síntoma no identifica necesariamente una causa.
4. Aislar una variable por vez: mismo inventario, versión, destino y alcance.
   No repetir indiscriminadamente una operación que ya falló.
5. Si se requiere un cambio, documentar efecto, responsables, precondiciones,
   respaldo verificado, criterios de aceptación y reversión. Pedir autorización.
6. Repetir la comprobación que falló y las comprobaciones de regresión aplicables.
   Registrar también qué no se probó. Un resultado nuevo no borra el fallo inicial.
7. Cerrar solo si se cumplen los criterios; si no, escalar con evidencias saneadas.

Detenerse ante EIO, volumen equivocado, pérdida de identidad SSH/TLS, hashes
inesperados, destino ambiguo, falta de autorización, respaldo no verificable,
exposición de secretos o cambios ajenos al alcance. No pasar a la siguiente
fase porque un control posterior parezca funcionar. Ante indicios de compromiso,
contener y escalar según el propietario; no destruir registros para ocultar el fallo.

| Síntoma | Primera rama de diagnóstico |
|---|---|
| Input/output error, archivo ilegible o SHA-256 distinto | Integridad y almacenamiento (secciones 3 y 12) |
| ImportError, colección ausente o ambigua | Controlador y dependencias (4) |
| YAML inválido, role not found, módulo no resuelto | Validación local (5 y 6) |
| No hosts matched o guarda rechazada | Inventario y autorización (6) |
| UNREACHABLE, huella SSH o certificado incorrecto | Transporte e identidad (7 y 8) |
| sudo falla, APT o DNF devuelve error | Privilegios y paquetes (7 y 9) |
| Apache activo pero HTTP falla | Servicio, listener, contenido, red y firewall (10) |
| Windows no contiene el archivo esperado | Estado Windows (8) |
| Segunda ejecución registra changed | Idempotencia y mantenimiento (11) |
| Mac con presión de memoria | Recursos y virtualización (12) |

## 3. Integridad profesional y selección de archivos

Un manifiesto SHA-256 contiene una referencia del contenido por ruta relativa.
Un hash coincidente acredita igualdad de bytes con la referencia confiable; no
prueba autoría, ausencia de vulnerabilidades, identidad del dispositivo, permisos
ni disponibilidad futura. Verificar primero el hash del propio manifiesto con
una referencia independiente y confiable. No regenerarlo sobre datos dudosos
para convertir un fallo en un aparente PASS.

La auditoría de integridad emplea una lista de inclusión con los archivos de
cada línea base, 39 en V9 y 49 en V12. Antes de
leerlos, comprobar la raíz real y, en almacenamiento externo, el volumen
esperado. Rechazar rutas absolutas, componentes de ascenso, duplicados, enlaces
simbólicos y tipos inesperados en las rutas autorizadas. Leer solo los archivos
incluidos; una discrepancia de nombre, contenido o lectura debe detener la
reconciliación. El inventario operativo no forma parte de esa selección.

La presencia de entradas adicionales no implica necesariamente corrupción. Un
archivo .DS_Store es metadato de Finder; los auxiliares AppleDouble tienen
nombres que comienzan por ._. Una lista de inclusión puede permitir recuperar
los archivos esperados sin leer ni copiar el contenido de los adicionales. La
copia limpia resultante debe reconciliarse con la lista exacta. La política de
exclusión Git, los criterios del validador estático y la lista de inclusión no
son equivalentes: no presumir que .DS_Store está excluido por el validador.

En macOS, desde una copia profesional de confianza, se puede calcular el hash
de un documento conocido sin modificarlo (clase L):

~~~sh
shasum -a 256 docs/troubleshooting.md
~~~

Comparar el resultado con una referencia externa de la misma versión. Este
comando ilustrativo no verifica el resto del árbol ni la autenticidad del
manifiesto. Si se investiga un soporte con EIO no ejecutar lecturas repetidas
hasta evaluar el estado y proteger los datos. No leer inventarios privados para
buscar diferencias en un conjunto que solo contiene archivos profesionales.

## 4. Controlador, Python y dependencias

Usar un entorno virtual dedicado y el intérprete explícito del mismo entorno.
La guía de [instalación](setup.md) distingue instalación básica, artefactos
exactos y reconstrucción sin índices. La primera fija cuatro dependencias
directas, no la clausura transitiva de 18 paquetes de la referencia histórica.

Ejemplo local (L) desde la raíz de una copia limpia, con .venv ya preparado:

~~~sh
(
  set -eu
  .venv/bin/python --version
  .venv/bin/python -m pip check
  .venv/bin/python -I -B -c 'import ansible, yaml, jinja2, winrm; print("Imports: OK")'
  .venv/bin/python -I -B -m ansible.cli.adhoc --version
)
~~~

Si falla una importación, confirmar qué intérprete ejecuta el proceso. Ansible
y pywinrm instalados en entornos diferentes no solucionan un fallo WinRM. No
instalar globalmente ni usar sudo pip. pip check comprueba coherencia de las
dependencias declaradas, no integridad del contenido instalado ni vulnerabilidades.
Si se sospecha deriva del entorno, reconstruir uno nuevo con la referencia y
artefactos verificados conforme a setup.md; no modificar el entorno acreditado
sin respaldo y aprobación. Una discrepancia de hash no se soluciona retirando
la opción de verificación. La versión histórica no es una recomendación de
actualización ni una garantía de soporte de seguridad futuro.

### Colección Windows: ausencia, ambigüedad o versión incorrecta

validate_ansible.py resuelve la colección por --collections-path, después por
ANSIBLE_COLLECTIONS_PATH y, en ausencia de ambos, busca una única raíz entre
.venv/collections y sys.path. Una configuración explícita vacía, relativa o con
separadores de múltiples rutas se rechaza; no se recurre silenciosamente a otra.
La raíz contiene ansible_collections/ansible/windows/MANIFEST.json. El código
resuelve la raíz, exige un manifiesto regular que no sea un enlace y permanezca
dentro de ella, y verifica namespace, nombre y versión de requirements de
colecciones. Esto no sustituye una auditoría de todos sus archivos.

Ejemplo L con .venv y su colección local ya instalados:

~~~sh
(
  set -eu
  .venv/bin/python -I -B scripts/validate_ansible.py \
    --collections-path "$PWD/.venv/collections"
)
~~~

Para un entorno externo usar su intérprete y raíz absoluta correspondientes;
no copiar ciegamente rutas de otro equipo. Si hay varias copias, identificar la
acreditada antes de seleccionar una. Si falta o no coincide, comprobar los
artefactos y preparar una nueva instalación autorizada. La comprobación de
MANIFEST.json, la verificación offline de Galaxy y la comparación con el archivo
de distribución acreditado tienen alcances distintos. Consultar setup.md para
las tres; históricamente se verificaron 608 archivos declarados de la colección.

## 5. Validadores locales: ejecución e interpretación

Ejecutar desde una copia limpia, sin inventario privado, con dependencias de
confianza ya instaladas. No se necesitan VM encendidas. Los comandos no instalan
paquetes ni ejecutan las tareas de los playbooks. El aislamiento del entorno
no equivale a un sandbox de red del sistema operativo.

~~~sh
(
  set -eu
  .venv/bin/python -I -B scripts/validate_static.py
  .venv/bin/python -I -B scripts/validate_ansible.py \
    --collections-path "$PWD/.venv/collections"
)
~~~

| Salida | validate_static.py | validate_ansible.py |
|---|---|---|
| 0 | Controles ejecutados sin fallos | Comprobaciones locales ejecutadas sin fallos |
| 1 | Al menos un fallo de validación o excepción capturada durante main | Fallo de una comprobación ejecutada |
| 2 | Importación de PyYAML/Jinja2 fallida | Prerrequisito o infraestructura local incorrectos; también error de argumentos |

Una excepción no contemplada puede producir otra salida. No interpretar solo
el código: examinar contadores, mensajes y completitud. En la línea base V12
se esperan 156 controles estáticos sin fallos, 19 YAML, 18 comprobaciones
locales sin fallos y ocho etiquetas syntax y ocho hosts; en el árbol histórico
de V9, 146 controles. No sumar 156 a 18: la comprobación estática es una de
las 18. Cualquier modificación del alcance
puede cambiar los contadores; no alterar los scripts para forzar los números.

validate_static.py recorre las entradas elegibles, rechaza enlaces simbólicos,
lee YAML con un cargador seguro que detecta claves duplicadas y revisa la
configuración, los grupos, las guardas, los módulos, handlers, permisos y el
render de Jinja2 con StrictUndefined y escape de HTML. Comprueba claves sensibles
en YAML y marcadores de claves privadas en ciertos archivos; omite Markdown y
Python en esa última búsqueda. No es un escáner universal de secretos. Excluye
inventories/local, auxiliares ._ y directorios concretos; su alcance no es el
mismo que el índice Git ni una auditoría por manifiesto.

Ante YAML inválido, revisar sangría, tipos y claves duplicadas en una copia de
trabajo. No volver a serializar indiscriminadamente todo el árbol. Si aparece
validación incompleta, revisar la excepción y la estructura esperada sin
rellenar claves arbitrariamente. Un cambio en una plantilla o handler exige
comprobar que conserva el comportamiento deseado, no solo el nombre.

validate_ansible.py crea un entorno temporal, con HOME y TMPDIR propios y
variables de configuración seleccionadas. Usa el inventario de ejemplo YAML,
deshabilita la caché de inventario y limita la búsqueda de colecciones. Ejecuta
primero el validador estático y la versión de Ansible; detiene la secuencia si
falla una de esas dos comprobaciones. Cada proceso tiene un timeout de 60 s;
si vence, el control falla. Un fallo de sintaxis o destinos posterior no implica
que se omitan los restantes. Revisar SUMMARY y Checks not run cuando aparezca.
Los registros sustituyen algunas rutas locales, pero no garantizan anonimato.

## 6. Sintaxis, inventario, roles y autorización

--syntax-check analiza el playbook y la resolución local de imports, roles y
módulos; no ejecuta tareas ni demuestra compatibilidad del destino. --list-hosts
lista los destinos de los plays, no verifica que estén encendidos o accesibles.
El ejemplo contiene ubuntu_server, fedora_server y win11: los dos primeros
pertenecen a linux y el último a windows. Sus direcciones son ficticias.

| Playbook | Grupo esperado en el ejemplo |
|---|---|
| primer_playbook.yml | ubuntu |
| playbook_multiplataforma.yaml | linux |
| playbook_con_rol.yaml | linux |
| windows_setup.yml | windows |
| site.yml | ubuntu, linux, linux, windows (cuatro imports) |
| maintenance.yml | ubuntu |
| verify_linux.yml | linux |
| verify_windows.yml | windows |

Ante No hosts matched, revisar la ruta del inventario, el grupo del play, los
alias y el patrón de --limit. Una coincidencia vacía no es una operación exitosa
sobre los sistemas esperados. No ampliar el patrón a all para evitar el fallo.
Role not found: comprobar raíz del proyecto, ansible.cfg y roles_path; no
instalar otro rol con el mismo nombre para ocultar la discrepancia. Module not
found: confirmar la colección y el intérprete del apartado 4, sin reemplazar
módulos por comandos arbitrarios.

Los siete plays distintos comienzan con gather_facts desactivado y la guarda
importada desde [authorize.yml](../playbooks/tasks/authorize.yml). Exige
lab_execution_authorized evaluado como verdadero, rechaza el alias localhost y
la conexión local. En Linux se recopilan facts después de la autorización;
el mantenimiento exige antes una segunda guarda, lab_maintenance_authorized.
site.yml importa cuatro playbooks y no incluye mantenimiento ni verificación.

Un rechazo de la guarda es el comportamiento preventivo esperado cuando no hay
autorización. La existencia de una variable no equivale a aprobación humana.
No omitir la guarda con etiquetas, iniciar a mitad de un play, alterar variables
o utilizar ad hoc para eludirla. Las guardas no son una barrera absoluta ante
un operador que controla el código. Antes de cualquier operación R o C, revisar
el inventario operativo en su ámbito privado, los destinos efectivos y el alcance
aprobado. Los playbooks de tests también requieren autorización.

## 7. Linux: SSH, identidad, privilegios y Python remoto

Separar resolución de nombre/dirección, ruta de red virtual, escucha TCP,
negociación SSH, identidad del servidor, autenticación de la cuenta y elevación
sudo. Una respuesta TCP no prueba identidad ni privilegios. No diagnosticar un
problema de contraseña antes de establecer qué servidor recibe la conexión.

Desde la consola local de una VM autorizada, ejemplos R de consulta:

~~~sh
uname -m
cat /etc/os-release
python3 --version
systemctl is-active sshd
~~~

En Ubuntu la unidad puede ser ssh.service en vez de sshd.service; consultar
el nombre instalado y no interpretar una unidad ausente como caída de toda la
red. La consulta puede devolver código distinto de cero cuando el servicio no
está activo. Verificar la huella de la clave del servidor mediante una consola
o canal independiente confiable, comparándola con la identidad esperada. Si
cambia, detenerse; confirmar una rotación autorizada o investigar suplantación.
No eliminar entradas de known_hosts automáticamente ni desactivar host_key_checking.

Si la autenticación falla, revisar la cuenta y la clave autorizada, los permisos
y las políticas del servidor. No compartir claves privadas ni volcar inventario.
Si falla sudo, distinguir falta de autorización, solicitud de contraseña y
restricciones de la cuenta; revisar con el administrador de la VM las reglas
aplicables. La existencia de un acceso SSH no implica que la cuenta pueda
administrar paquetes. No ampliar sudoers indiscriminadamente ni desactivar
controles de autenticación. La configuración de ejemplo usa SSH y sudo, pero
no contiene credenciales. Para la ejecución legítima, consultar setup.md.

El Python remoto es independiente del Python del controlador. Confirmar versión,
arquitectura y dependencias del módulo antes de corregir errores de intérprete.
No cambiar interpreter_python al azar. Si los facts de distribución no coinciden
con Ubuntu o Fedora, no forzar las condiciones del rol para operar sobre otra
plataforma. Escalar como destino o compatibilidad fuera de alcance.

## 8. Windows: WinRM HTTPS, identidad y archivo de prueba

La configuración de ejemplo usa winrm, puerto TCP 5986, HTTPS, NTLM y
ansible_winrm_server_cert_validation: validate, sin become. El controlador
necesita pywinrm y la colección ansible.windows. La preparación del listener,
la cuenta y la confianza del certificado es manual; el playbook Windows no
crea esos prerrequisitos.

Separar fallo de resolución y conectividad, listener, negociación TLS,
validación de certificado, autenticación NTLM y permisos de la cuenta.
Un certificado debe estar vigente, ser de confianza y cubrir el nombre o IP
usado mediante el SAN correspondiente. La existencia de un listener HTTPS no
prueba que el cliente esté validando la identidad. No habilitar tráfico HTTP
5985 ni desactivar validación de certificados para sortear el problema.

Ejemplos R desde PowerShell en la consola autorizada de Windows (pueden requerir
privilegios; las salidas son privadas y deben revisarse antes de compartir):

~~~powershell
Get-Service WinRM
winrm enumerate winrm/config/listener
Get-NetTCPConnection -LocalPort 5986 -State Listen
Get-Item WSMan:\localhost\Service\AllowUnencrypted
Get-NetFirewallProfile | Select-Object Name, Enabled, DefaultInboundAction
~~~

La ausencia de un socket esperado requiere investigar, no crear automáticamente
un listener. Examinar además las reglas efectivas, perfil de la interfaz y
origen autorizado; la política general del firewall no prueba que una regla
concreta sea correcta. El certificado del listener debe corresponder al que se
verifica en el controlador. Si falla la autenticación, revisar el método y la
cuenta, sin registrar contraseñas ni reducir la seguridad. HTTPS protege el
transporte cuando TLS se valida correctamente; NTLM es el método de autenticación,
no sustituye la identidad TLS. No se afirma que toda configuración posible de
WinRM o de NTLM esté cubierta por esta comprobación.

[windows_setup.yml](../playbooks/windows_setup.yml) crea C:\Ansible y escribe
C:\Ansible\prueba.txt con el contenido fijo Configurado con Ansible. El test
[verify_windows.yml](../tests/verify_windows.yml) consulta la carpeta, verifica
que es directorio, consulta el archivo y compara el SHA-256 con el texto
esperado. Una diferencia puede deberse a edición, ruta, codificación o salto de
línea; no basta con que el nombre del archivo exista.

Ejemplo R de contraste local en la consola, sin imprimir el contenido:

~~~powershell
Get-Item -LiteralPath 'C:\Ansible'
Get-FileHash -LiteralPath 'C:\Ansible\prueba.txt' -Algorithm SHA256
~~~

Comparar con el SHA-256 del texto UTF-8 sin BOM ni salto final, calculado en
el controlador con una referencia conocida. Los casos de archivo ausente y
hash diferente deben clasificarse por separado. No ejecutar el playbook de
configuración como simple diagnóstico: sobrescribe el archivo si difiere y
requiere aprobación C. El laboratorio no incluye AD DS, GPO, WSUS ni dominios.

## 9. Paquetes, distribución y repositorios

Ubuntu instala utilidades mediante APT y Apache como apache2; Fedora instala
htop y httpd mediante DNF. El rol usa state: present, no una actualización
general. En Ubuntu actualiza la caché según apache_cache_valid_time; la
referencia documentada es 3600 segundos. En Fedora revisar la versión real,
Python remoto, dependencias y compatibilidad del backend DNF o DNF5 si falla.
No asumir una versión Fedora concreta a partir del nombre de la VM.

Comprobar primero recursos, almacenamiento libre, resolución y acceso a los
repositorios autorizados, reloj, certificados, bloqueo por otro gestor de
paquetes, paquetes disponibles y privilegios. No borrar archivos de bloqueo
ni matar procesos de APT/DNF sin identificar la operación activa. Un error
TLS del repositorio no justifica desactivar la comprobación de certificados.
No cambiar repositorios o instalar dependencias globales como primer intento.
Cualquier actualización de índices, instalación o reparación es una operación C.

maintenance.yml es distinto: actualiza la caché y ejecuta upgrade: dist en
Ubuntu. Puede cambiar numerosos paquetes y no reinicia automáticamente el
sistema. Requiere aprobación adicional, ventana de mantenimiento, espacio,
respaldo y plan específico de recuperación. No tratarlo como un diagnóstico ni
incorporarlo a site.yml para corregir indiscriminadamente un fallo de paquetes.

## 10. Apache: servicio, plantilla, permisos y HTTP

[El rol Apache](../roles/apache/tasks/main.yml) valida la distribución,
instala apache2 o httpd, inicia y habilita el servicio y copia una plantilla
Jinja2 en /var/www/html/index.html, propietario y grupo root, modo 0644. Los
handlers de reinicio correspondientes se notifican cuando cambia la plantilla.
La notificación no garantiza que el reinicio se ejecute si un fallo posterior
impide procesar el handler. Un HTML estático no necesita necesariamente reiniciar
Apache; el comportamiento se conserva del proyecto académico.

[verify_linux.yml](../tests/verify_linux.yml) obtiene facts, comprueba los
servicios en estado running y enabled, exige archivo regular con UID/GID 0 y
modo 0644, y consulta HTTP desde el controlador mediante delegate_to: localhost,
sin become, proxy ni seguimiento de redirecciones. Exige HTTP 200 y comprueba
hostname, distribución y encabezado con escape HTML. Las tareas HTTP y de
contenido usan no_log: true; no retirar esa protección para publicar un log.

Si el servicio está inactivo, comprobar la unidad correspondiente y los logs
locales. Ejemplos R en una VM autorizada (seleccionar solo el bloque de su
sistema; una unidad ausente o un estado inactivo pueden devolver error):

Ubuntu:

~~~sh
systemctl status apache2 --no-pager
systemctl is-enabled apache2
~~~

Fedora:

~~~sh
systemctl status httpd --no-pager
systemctl is-enabled httpd
~~~

En ambos sistemas, si el archivo y las herramientas existen:

~~~sh
stat -c '%F %u %g %a' /var/www/html/index.html
ss -ltn
curl --noproxy '*' --max-time 10 -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1/
~~~

No se sigue una redirección; un código HTTP distinto de 200 puede producir
salida de curl 0, por lo que hay que examinar el código mostrado. La consulta
loopback no acredita el acceso desde el controlador ni que la página sea la
esperada. Revisar dirección de escucha, virtual host, ruta y permisos, logs,
contexto SELinux en Fedora y configuración efectiva del firewall. Si localhost
responde 200 y el controlador falla, centrar el diagnóstico en la ruta y las
restricciones de acceso externo, sin descartar diferencias de virtual host.
Una consulta equivalente desde el controlador a la dirección real requiere
aprobación R; no usar la dirección ficticia ni publicar la real.

Una respuesta 200 con contenido distinto es un fallo de verificación: revisar
la plantilla, las variables, los facts y la página realmente servida. No
modificar el test para aceptar cualquier página. No usar chmod 777 ni desactivar
SELinux. Una corrección del firewall debe limitar origen, destino, servicio,
protocolo y alcance de persistencia, previa aprobación C y respaldo; no abrir
HTTP a todas las redes. Verificar después desde el controlador y documentar
qué no se ha probado, incluido reinicio si no se ha realizado.

## 11. Idempotencia, cambios parciales y mantenimiento

Idempotencia significa que repetir una operación sobre un estado ya conforme no
requiere cambios adicionales bajo condiciones equivalentes. Las 23 tareas de
verificación históricas no registraron cambios, pero consultaban el estado:
no equivalen a dos aplicaciones consecutivas de los playbooks de configuración.

Ante changed en una segunda aplicación autorizada, identificar la tarea exacta,
las variables, la caché de paquetes, el estado inicial y los efectos externos.
Una renovación de caché, un cambio de repositorio, una edición de la página o
una notificación de handler puede explicar el resultado. No imponer changed_when
false ni eliminar handlers para que el resumen parezca idempotente. Comparar
estado antes/después, distinguir cambios legítimos de deriva y no asumir que
una ejecución fallida se revierte automáticamente.

Un play puede dejar cambios parciales antes de un fallo. La recuperación de
paquetes, archivos, servicios y configuración requiere respaldos específicos;
no existe un rollback universal de Ansible. Un modo check tampoco garantiza
seguridad o fidelidad de todos los módulos y puede contactar con los destinos.
Las pruebas funcionales y las aplicaciones deben autorizarse separadamente.

## 12. Almacenamiento y recursos del controlador

Un error EIO (Input/output error, errno 5 en macOS) significa que una operación
de entrada/salida falló; no determina por sí solo si la causa es un cable,
puerto, sistema de archivos o dispositivo. Un directorio accesible y SMART
Verified no garantizan que cada archivo se pueda leer. El espacio ocupado
puede ser un factor operativo, pero no prueba la causa del error.

Ante EIO: detener operaciones sobre el volumen, no repetir escrituras ni
restauraciones automáticas, registrar la operación y ruta relativa afectada,
comprobar si existen respaldos independientes y verificar las copias disponibles
en otro soporte. No ejecutar reparación del sistema de archivos sin evaluar
riesgo y proteger previamente los datos. Si hay indicios de deterioro, priorizar
recuperación especializada. No formatear ni desconectar a la fuerza durante
operaciones de escritura.

Ejemplos de identificación de solo lectura (L), macOS, con un volumen ficticio
que debe sustituirse por el punto de montaje correcto:

~~~sh
/usr/sbin/diskutil list external physical
/usr/sbin/diskutil info '/Volumes/LAB-EXAMPLE'
~~~

Identificar volumen, UUID, sistema de archivos y dispositivo. El número diskN
puede variar tras reconectar; no utilizarlo como identidad persistente. Si se
ha detenido toda actividad y resulta seguro, expulsar normalmente y comprobar
cable/puerto antes de reconectar. No forzar la expulsión. Solo después de valorar
el riesgo, reconciliar la lista de archivos autorizados una vez, deteniéndose
ante el primer EIO. Un PASS de los archivos autorizados acredita su
integridad en ese momento, no la salud del resto del soporte. ExFAT no
proporciona la misma semántica de permisos POSIX que un sistema nativo de
macOS; los modos visibles
pueden ser sintetizados por el montaje y no prueban protección efectiva.

Recuperación preventiva: usar una copia interna y respaldos de documentos de
una línea base confiable. Verificar cada archivo de la lista, reconstruir en un
directorio nuevo, no copiar entradas adicionales y verificar de nuevo el árbol
exacto. Una copia en el mismo disco físico no es un respaldo independiente.
No eliminar las referencias históricas ni sobrescribir las fuentes recuperadas.

En el controlador histórico de 8 GiB de RAM, la asignación nominal conjunta
de las VM académicas supera la memoria física; no implica que todas se hayan
ejecutado simultáneamente. Ante presión de memoria, observar Monitor de
Actividad, cerrar aplicaciones no necesarias de manera ordenada y utilizar una
VM cada vez cuando proceda. No terminar procesos a la fuerza durante cambios.
Las validaciones locales no requieren VM. No confundir lentitud por memoria con
un fallo de red o de módulo; revisar también disco disponible y carga del sistema.

## 13. Gestión de cambios, respaldo y rollback

Consultar [decisiones](decisions.md) y [seguridad](security.md). Para una
modificación documental o de configuración local, verificar primero la línea
base y el alcance. Guardar originales, candidatos, manifiestos, diferencias y
modos observables en una ubicación protegida que no se publique. Validar los
candidatos en una copia de trabajo aislada antes de aplicarlos. Obtener permiso
expreso para los archivos y hashes exactos.

En almacenamiento fiable, preparar archivos temporales en el mismo directorio
que su destino, verificar los bytes y preservar los modos cuando el sistema de
archivos lo permita. Comprobar la identidad del volumen y los hashes previos
antes de sustituir cada archivo. Una sustitución mediante rename/replace puede
ser atómica individualmente; dos archivos no forman por ello una transacción
atómica ni se garantiza durabilidad frente a pérdida de alimentación. Verificar
el resultado después de cada sustitución y reconciliar todo el conjunto.

Si una comprobación posterior falla, detener la aplicación. Antes de intentar
rollback conjunto, comprobar que el almacenamiento está estable, que los
archivos afectados coinciden con estados antiguo o nuevo esperados, que los
restantes no han sufrido cambios y que los respaldos son íntegros. Si existe
EIO, desconexión, modificación de terceros o identidad incierta, no realizar
escrituras automáticas adicionales: conservar las evidencias y escalar. La
restauración de documentos tampoco revierte modificaciones remotas. Si procede
recuperar, verificar cada original restaurado y repetir la regresión aplicable.
No declarar un rollback satisfactorio hasta comprobar el manifiesto anterior.

Para operaciones C remotas, definir respaldo y estrategia por tipo de recurso,
impacto, ventana y condiciones de retorno. Una instantánea de VM puede ser útil
si es coherente y está autorizada; no equivale a copia de seguridad independiente
ni asegura restauración de toda la infraestructura. No existe un procedimiento
de recuperación integral de invitados acreditado por este laboratorio.

## 14. Evidencias, saneamiento y escalado

Conservar el registro original en almacenamiento privado con acceso restringido.
Preparar un extracto publicable por separado, con rutas relativas, alias de
ejemplo, versiones, operación, criterios y resultado. No incluir inventarios
operativos, credenciales, tokens, claves privadas, rutas de usuario, direcciones
reales, huellas de certificados internos ni logs de alta verbosidad. Los datos
de conexión y la salida de comandos de firewall o certificados pueden ser
sensibles incluso sin contener contraseñas. No revelar contenido protegido
por no_log. Revisar manualmente las copias saneadas antes de publicarlas.

Plantilla de registro (ejemplo sin datos operativos):

~~~text
Incidencia: ID de referencia
Estado: ABIERTA / CONTENIDA / RESUELTA / ESCALADA
Linea base y versiones: referencia acreditada
Sintoma y alcance: descripcion saneada
Hipotesis: causas posibles, no confirmadas
Evidencias: referencias protegidas y hashes
Autorizacion: clase y alcance aprobados
Intervencion: cambio minimo o ninguna modificacion
Validacion: controles ejecutados y resultados
Limitaciones: comprobaciones no realizadas
Recuperacion: respaldo, estado y criterio de parada
Siguiente accion: responsable y condicion de cierre
~~~

Un PASS exige tanto evidencia suficiente como cumplimiento del alcance. Un
control omitido no es PASS. Si el incidente continúa, mantenerlo abierto y
transferir únicamente información necesaria al responsable del componente.
La detección heurística de secretos y las exclusiones Git no autorizan la
publicación. Ver [evidencias](evidence/README.md) y [publicación](publication.md).

## 15. Casos históricos y condiciones de cierre

### Fallo de HTTP en Fedora

La regresión histórica detectó que el servidor respondía localmente pero la
consulta del controlador fallaba. Se aisló la restricción de firewall y se
aplicó un cambio autorizado limitado al acceso necesario desde el controlador,
con respaldo previo y comprobaciones de la configuración. La verificación
Linux posterior fue satisfactoria. No se acredita una nueva prueba de reinicio
ni se generaliza la regla a otras redes. El caso demuestra que servicio activo
y disponibilidad remota son comprobaciones distintas.

### WinRM y validación de identidad

En la preparación histórica se reforzó el acceso por HTTPS, restringiendo
el firewall al origen autorizado y deshabilitando el acceso HTTP innecesario;
se verificó la identidad TLS y se completó el test de Windows posteriormente.
Estos resultados corresponden al entorno histórico, no a cualquier listener
WinRM ni a una nueva instalación. Mantener la validación de certificados,
verificar identidad y limitar la superficie de acceso son condiciones de cierre.

### Validación local y dependencias

Las pruebas negativas históricas comprobaron el rechazo de dependencias
faltantes, rutas explícitas de colecciones incorrectas y configuraciones de
entorno no deseadas. Se acreditó una reconstrucción aislada en macOS ARM64 con
18 artefactos Python verificados y la colección Windows de referencia. No se
probó la reconstrucción íntegra de los destinos ni toda plataforma compatible.

### EIO y discrepancia estructural en una copia interna

Durante una revisión documental se produjo un EIO al leer un archivo del
conjunto profesional de un SSD externo. La auditoría se suspendió antes de
aplicar cambios. La inspección del volumen no confirmó la causa. Se localizaron
copias internas y respaldos acreditados; una primera comprobación estricta del
árbol se detuvo por una entrada adicional. La recuperación selectiva identificó
.DS_Store y verificó los 39 archivos autorizados. Se reconstruyeron dos conjuntos
limpios de 39 archivos cada uno sin acceder al SSD ni modificar las fuentes.

Tras una reconexión del SSD, la lectura de los 39 archivos coincidió con el
manifiesto. La revisión documental y la aplicación autorizada posterior
superaron sus controles, sin recurrir al rollback. No se determinó la causa
original del EIO ni se certificó la salud física del soporte. Las copias internas
no eran físicamente independientes entre sí. No publicar los registros internos
ni extrapolar la recuperación del conjunto profesional al resto de la unidad.

### Cierre de una intervención

Para una modificación documental, verificar los archivos autorizados y los
restantes, referencias de recuperación y validaciones locales. Para una
intervención remota, repetir la consulta que falló y las verificaciones
operativas aprobadas en los destinos exactos. Diferenciar PASS local, PASS
funcional histórico y pendiente de comprobación. El manual no autoriza una
intervención, no prueba sus comandos en todos los entornos y no cierra por sí
solo los riesgos de credenciales históricas ni la auditoría de publicación.
