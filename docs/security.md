# Seguridad

Este documento describe el modelo de confianza del laboratorio, sus controles,
las comprobaciones de seguridad realizadas y los riesgos pendientes. No
constituye una auditoría de seguridad ni una certificación. La preparación de
los sistemas se detalla en [setup.md](setup.md) y las pruebas, en
[testing.md](testing.md).

## Alcance y modelo de confianza

| Elemento | Confianza y responsabilidad |
|---|---|
| Controlador | Equipo de confianza del operador; ejecuta Ansible, conserva el inventario privado y realiza las consultas HTTP de verificación |
| Sistemas administrados | Ubuntu Server, Fedora Server y Windows 11 de laboratorio, preparados manualmente; su acceso remoto debe limitarse a la red de administración |
| Inventario de ejemplo | Público y ficticio; sirve para validar, no para operar |
| Inventario privado y credenciales | Fuera del conjunto publicable, bajo control del operador |
| Propietario de los sistemas | Autoriza cada operación y su alcance |

Los controles buscan reducir el riesgo de ejecuciones accidentales, de
conexiones con sistemas suplantados, de exposición de credenciales y de
publicación de datos privados. No protegen frente a un controlador
comprometido, frente a quien puede modificar el código o los parámetros de
ejecución, ni frente a vulnerabilidades de los sistemas o de las dependencias.
Es un laboratorio de demostración, no un entorno de producción.

## Separación pública/privada

El conjunto profesional está separado del directorio académico original del
TFG y de sus copias privadas, que quedan fuera de él y pueden contener
credenciales históricas del laboratorio. Solo el conjunto profesional está
destinado a publicarse. El inventario operativo, las credenciales, las claves,
los certificados privados, las copias de seguridad y las imágenes de disco
deben permanecer fuera de él.

Ningún documento publicable debe incluir direcciones operativas, nombres
reales de equipos, usuarios privados, rutas personales, huellas o claves
reales, información de recuperación ni hashes de archivos privados.

## Gestión de inventarios

| Inventario | Contenido | Uso |
|---|---|---|
| inventories/example/ | Direcciones TEST-NET, dominio .example, sin credenciales y lab_execution_authorized: false | Predeterminado en ansible.cfg; lo usan los validadores |
| inventories/local/ | Direcciones, usuarios y parámetros de confianza reales; los secretos que se conserven, cifrados | Operaciones autorizadas, seleccionado de forma explícita |

inventories/local/ está excluido por .gitignore y por el validador estático, y
ningún validador lo utiliza. La habilitación de las guardas no debe quedar
persistente en ningún inventario: corresponde a cada operación autorizada. Los
datos reales nunca deben copiarse al inventario de ejemplo. La preparación del
inventario privado figura en [setup.md](setup.md).

## Credenciales y almacenamiento

| Elemento | Tratamiento |
|---|---|
| Inventario ficticio | Sin credenciales; el validador estático lo comprueba de forma heurística |
| Inventario operativo privado | Fuera del conjunto publicable, con permisos restrictivos |
| Variables sensibles | Nunca en texto claro en archivos versionables ni en argumentos de línea de comandos |
| Credenciales interactivas | Contraseña de sudo y credencial WinRM solicitadas al ejecutar, cuando proceda |
| Almacenamiento cifrado | Ansible Vault para las variables que deban conservarse, con su contraseña fuera del proyecto |
| Exclusiones Git | Patrones para el inventario privado, archivos de entorno, contraseñas de Vault, claves, certificados, registros y copias temporales o de seguridad |
| Auditoría previa a la publicación | Revisión del conjunto final, del índice y del historial antes de publicar |

El validador estático rechaza en los YAML las claves cuyo nombre contiene
password, passwd, token o secret, y los bloques de clave privada en los
archivos que no son Markdown ni Python. Es un control heurístico, no un
escáner universal de secretos.

Una auditoría heurística histórica del conjunto profesional examinado no
encontró candidatos a secretos ni metadatos operativos. Ese resultado no
garantiza la ausencia de información sensible. Las credenciales históricas,
conservadas fuera del conjunto, eran exclusivas del laboratorio y no se
reutilizan fuera de él, según su titular. Su rotación o invalidación no está
acreditada: deben considerarse potencialmente válidas para aquellos sistemas y
rotarse antes de reutilizarlos, reactivarlos o exponerlos. .gitignore no
protege los archivos que ya estén en el índice de Git.

## Verificación de identidades SSH

ansible.cfg mantiene host_key_checking = True, y el validador estático lo
comprueba; validate_ansible.py también activa esa verificación en su entorno
aislado. La configuración pública de Linux solo define la conexión SSH, el
usuario genérico y el método de elevación; las direcciones, claves y huellas
reales pertenecen al inventario privado y al controlador. En una operación
autorizada:

- La huella de la host key de cada servidor se verifica por un canal
  independiente antes de aceptarla, y se conserva en el known_hosts del
  controlador, fuera del proyecto.
- Una advertencia de identidad cambiada se investiga antes de continuar; la
  entrada de known_hosts no se elimina sin confirmar la nueva huella.
- La cuenta de automatización está autorizada para el laboratorio, usa una
  clave individual, preferiblemente con passphrase y agente, y tiene solo los
  privilegios necesarios.
- No se desactivan host_key_checking ni la comprobación estricta de claves de
  SSH, y no se publican huellas ni claves.

Estas medidas reducen el riesgo de conectar con un sistema suplantado, pero no
garantizan la seguridad de la infraestructura SSH ni de los sistemas.

## WinRM HTTPS y certificados

inventories/example/group_vars/windows.yml fija WinRM sobre HTTPS en el puerto
TCP 5986, transporte NTLM, validación obligatoria del certificado y become
desactivado, y el validador estático comprueba esos valores. Para conectar:

- El certificado del listener debe ser válido para el nombre o la dirección
  de ansible_host, estar vigente y proceder de una autoridad en la que confíe
  el entorno Python del controlador.
- El destino debe identificarse por ese nombre o dirección, comprobado antes
  de operar.
- El firewall de Windows debe limitar el puerto 5986 a la red de
  administración, y WinRM no debe exponerse a Internet.
- La cuenta de automatización debe estar autorizada y limitada a los permisos
  necesarios.

HTTPS cifra el transporte y, con la validación del certificado, permite
comprobar la identidad del destino. Prescindir de ese cifrado o de la
validación del certificado incrementa los riesgos de interceptación, de
suplantación del destino y de compromiso de la autenticación o de los datos.
NTLM no transmite la contraseña en texto claro, pero un intercambio de
autenticación interceptado o retransmitido puede facilitar ataques contra la
cuenta. WinRM admite además otros mecanismos de protección de mensajes,
distintos del cifrado del transporte HTTPS, que este proyecto no ha evaluado ni
utiliza en sustitución de HTTPS. Por eso se exigen HTTPS, la validación del
certificado y conexiones cifradas, y no deben habilitarse el transporte sin
cifrar ni la omisión de la validación del certificado.

NTLM sobre HTTPS fue la elección histórica del laboratorio. En entornos
empresariales con Active Directory suele preferirse Kerberos, que queda fuera
del alcance actual.

En el laboratorio histórico se verificaron las condiciones del listener HTTPS
y se corrigió una configuración que permitía conexiones sin cifrar. Ese estado
satisfactorio es histórico, no una comprobación nueva, y los playbooks no
gestionan esa configuración.

## Autorización preventiva

playbooks/tasks/authorize.yml contiene una única aserción que exige:

- lab_execution_authorized verdadera; si no está definida se considera falsa,
  y el inventario de ejemplo la fija en false.
- Un destino distinto de localhost.
- Una conexión que no sea local.

Los siete playbooks con plays propios la importan como primera tarea previa,
con la etiqueta always, y desactivan gather_facts; en los plays Linux, los
facts se recopilan después de la guarda. Los playbooks de verificación exigen
la misma autorización. site.yml importa solo los cuatro playbooks de
configuración. maintenance.yml queda fuera de él y exige además
lab_maintenance_authorized, que el inventario de ejemplo no define y que, por
tanto, se considera falsa.

La guarda reduce el riesgo de ejecuciones accidentales, pero no es una
frontera de seguridad absoluta: no autentica a quien autoriza y puede eludirse
con opciones que omiten o saltan tareas, con comandos ad hoc, con otros
playbooks o modificando el código. El rol apache no la incorpora por sí mismo.
La autorización del propietario y la definición del alcance de cada operación
siguen siendo imprescindibles. Las pruebas locales sintéticas de las guardas
se describen en [testing.md](testing.md).

## Elevación de privilegios

| Ámbito | Elevación |
|---|---|
| Plays Linux | become: true en los plays y sudo como método, definido en inventories/example/group_vars/linux.yml |
| Consulta HTTP de verify_linux.yml | Delegada en el controlador, sin elevación |
| Plays Windows | Sin become; las tareas usan los permisos de la cuenta WinRM |

La contraseña de sudo debe solicitarse al ejecutar cuando sea necesaria. No
deben concederse reglas NOPASSWD amplias ni ampliarse sudoers sin revisión, y
la cuenta de automatización debe limitarse a los sistemas y operaciones
autorizados. maintenance.yml actualiza los paquetes de Ubuntu con privilegios
elevados; por eso exige una autorización adicional y debe ir precedido de un
plan de recuperación.

## Restricciones del firewall

Los playbooks no gestionan el firewall de los sistemas. En una instalación
nueva debe limitarse a lo necesario: SSH y HTTP desde el controlador en Linux,
y el puerto 5986 desde la red de administración en Windows. No deben
desactivarse globalmente el firewall ni SELinux.

Durante la regresión histórica, la configuración del firewall de Fedora Server
impidió inicialmente la consulta HTTP desde el controlador; se resolvió con un
cambio autorizado, limitado al acceso necesario desde el controlador.
[testing.md](testing.md) describe la incidencia. Los detalles operativos del
cambio no se publican, y no consta que su persistencia se haya comprobado
mediante un reinicio real.

## Integridad de dependencias y artefactos

| Control | Alcance |
|---|---|
| requirements.txt | Fija las cuatro dependencias directas; las transitivas pueden variar |
| Referencia con hashes de setup.md | 18 paquetes con SHA-256, instalables con verificación obligatoria de hashes |
| Archivo de ansible.windows | SHA-256 del archivo de distribución y comparación de la colección instalada con MANIFEST.json y FILES.json |
| validate_ansible.py | Identidad y versión de ansible.windows en un manifiesto que debe ser un archivo regular, no un enlace simbólico, dentro de la ruta de colecciones |

Los hashes acreditan que un artefacto coincide con la referencia, no que sea
fiable ni que esté libre de vulnerabilidades. No se ha realizado una auditoría
de vulnerabilidades de las dependencias, y su disponibilidad futura no está
garantizada. El conjunto no incluye los wheels ni el archivo de distribución
de ansible.windows. Los resultados de reconstrucción figuran en
[testing.md](testing.md).

## Exclusiones Git

.gitignore excluye entornos y cachés, archivos auxiliares del sistema
operativo y del editor, inventories/local/, archivos de entorno, archivos de
contraseña de Vault, archivos .vault, nombres genéricos de credenciales,
claves privadas y certificados, registros, artifacts/, evidencias privadas,
copias de seguridad y temporales, imágenes de disco y directorios de
almacenamiento privado del laboratorio. Complementa la lista explícita de
archivos publicables; no es una garantía absoluta.

| Nivel | Estado |
|---|---|
| Reglas de .gitignore | Definidas en el conjunto |
| Repositorio temporal de prueba | Resultado histórico: 17 de 17 casos de exclusión superados; los 39 archivos autorizados seguían siendo seleccionables |
| Índice de un repositorio real | Debe auditarse en cada repositorio que aloje el conjunto, con git check-ignore y la revisión de los archivos preparados |
| Historial de commits | Debe revisarse antes de cada publicación |
| Publicación | Requiere la autorización explícita del titular |

.gitignore solo afecta a los archivos no rastreados: no protege un archivo que
ya esté en el índice ni elimina datos del historial. Antes de publicar deben
revisarse el índice, cada commit y el contenido final.

## Comprobaciones de seguridad acreditadas

| Comprobación | Contexto | Resultado | Límite |
|---|---|---|---|
| Controles de seguridad del validador estático | Validación local de V12, durante la Parte 93 | Incluidos en los 156 controles satisfactorios; en la validación histórica de V9, en los 146 | Heurísticos y limitados a los archivos analizados; no conectan con los sistemas |
| Guardas de autorización | Histórico; pruebas locales sintéticas | 9 escenarios: 7 rechazos y 2 aceptaciones esperados | No son ejecuciones operativas |
| Identidad SSH | Histórico; regresión funcional | Conexiones satisfactorias con la host key verificada | Válida para aquellos sistemas y aquel momento |
| Certificado WinRM | Histórico; regresión funcional | Conexión WinRM HTTPS satisfactoria con el certificado validado | Válido para aquel sistema y aquel momento |
| Listener WinRM HTTPS | Histórico; preparación del laboratorio | Condiciones verificadas y configuración que permitía conexiones sin cifrar corregida | Estado no gestionado por los playbooks |
| Restricciones del firewall | Histórico; regresión funcional | Bloqueo inicial de la consulta HTTP hacia Fedora Server, resuelto con un cambio autorizado y limitado | Persistencia tras un reinicio real no comprobada |
| Auditoría heurística de secretos | Histórico | Sin candidatos a secretos ni metadatos operativos en el conjunto examinado | No garantiza la ausencia de información sensible ni acredita la rotación de credenciales |
| Exclusiones Git | Histórico; repositorio temporal | 17 de 17 casos superados | No sustituye la auditoría del índice ni del historial de un repositorio real |

Los controles del validador estático corresponden a la validación local de
V12, realizada durante la Parte 93 con el inventario ficticio y sin conexión
con los sistemas; las demás comprobaciones son históricas, anteriores a V9, y
no se han repetido sobre las líneas base posteriores. Ningún resultado se
extiende a modificaciones
posteriores, que requieren una nueva validación. [testing.md](testing.md)
clasifica las evidencias, y [evidence/README.md](evidence/README.md) describe
los resúmenes saneados incluidos; los registros detallados se conservan de
forma privada. La revisión que originó este documento se contrastó con el
código y la configuración mediante lectura, sin ejecutar validadores,
playbooks ni conexiones.

## Riesgos pendientes

- Rotación o invalidación no acreditada de las credenciales históricas del
  laboratorio, conservadas fuera del conjunto.
- Índice e historial de cualquier repositorio Git que aloje el conjunto, que
  requieren su propia auditoría.
- Guardas eludibles por quien controla la ejecución o el código.
- NTLM como autenticación del laboratorio, con limitaciones frente a Kerberos.
- Página de demostración servida por HTTP, que muestra el hostname y la
  distribución del sistema.
- Dependencias sin auditoría de vulnerabilidades y proyecto sin integración
  continua.
- Persistencia del cambio de firewall de Fedora no comprobada mediante un
  reinicio real.
- Vigencia y renovación de certificados no gestionadas por el proyecto.
- Versiones exactas y ciclo de soporte de los sistemas no documentados.
- Auditoría de secretos heurística, no exhaustiva.

## Condiciones antes de publicar

- Licencia MIT y atribución pública coherentes en LICENSE.md, los metadatos
  del rol y la documentación.
- Construcción del conjunto definitivo publicable y validación local de su
  línea base.
- Confirmación de que las credenciales históricas no forman parte del
  conjunto ni se reutilizan, y su rotación antes de reutilizar, reactivar o
  exponer los sistemas del laboratorio.
- Auditoría de secretos y datos operativos sobre el conjunto final, incluidas
  las evidencias.
- Revisión del índice y del historial del repositorio que vaya a publicarse,
  con la comprobación de las exclusiones mediante git check-ignore.
- Confirmación de que no se incluyen inventarios privados, claves,
  certificados, copias de seguridad ni imágenes de disco.
- Autorización explícita de publicación.

La lista general de preparación figura en [publication.md](publication.md).

## Limitaciones del modelo

- Supone un controlador de confianza y un operador autorizado.
- No integra un gestor de secretos ni gestiona certificados, cuentas o reglas
  de firewall.
- No endurece la configuración de SSH, WinRM ni de los sistemas operativos.
- No cubre Active Directory, GPO, WSUS ni la administración de dominios.
- No incluye análisis de vulnerabilidades, integración continua ni
  monitorización.
- Sus comprobaciones automáticas son heurísticas y locales; no demuestran la
  ausencia de riesgos.
