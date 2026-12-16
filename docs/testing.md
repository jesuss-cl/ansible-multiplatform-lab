# Pruebas y validación

Este documento describe las comprobaciones realizadas sobre el laboratorio,
los resultados acreditados, su alcance y las pruebas pendientes. La
instalación se detalla en [setup.md](setup.md) y los controles de seguridad,
en [security.md](security.md).

## Propósito y alcance

Los resultados de validación local vigentes se refieren a la línea base V12,
consolidada y certificada durante la Parte 93; los de V9, acreditada durante
la Parte 90 tras incorporar el manual de diagnóstico, se conservan como
históricos, igual que los resultados funcionales y de reproducibilidad,
anteriores a V9. «Vn» identifica las líneas base internas sucesivas del
conjunto profesional y «Parte N», la etapa de desarrollo en la que se obtuvo
cada resultado. Cada resultado se clasifica según su origen:

| Clase | Significado |
|---|---|
| Histórico | Registrado en una fase anterior a V9 y no repetido sobre ella; sus registros detallados se conservan de forma privada y algunos se resumen en evidencias saneadas |
| Validación local de V12 | Resultado de los validadores sobre los 49 archivos de V12, acreditado durante la Parte 93 sin conexión con los sistemas; su informe detallado se conserva de forma privada |
| Validación local de V9 | Resultado histórico de los validadores sobre los 39 archivos de V9, acreditado durante la Parte 90 sin conexión con los sistemas; su resumen estructurado figura en [evidence/local-validation.txt](evidence/local-validation.txt) |
| Evidencia incluida | Registro histórico de validación local y resúmenes saneados indexados en [evidence/README.md](evidence/README.md) |
| Revisión documental | Contraste de la documentación con el código o con las evidencias mediante lectura, sin ejecutar validadores, playbooks ni conexiones |
| Pendiente | Comprobación no acreditada por las evidencias disponibles, o que debe repetirse tras modificar el conjunto profesional |

Las modificaciones posteriores a la regresión funcional histórica se refieren
a los archivos del conjunto profesional, no a todo el entorno operativo:
afectaron a .gitignore, a la documentación, incluidos comentarios de
requirements.txt, a la licencia y a los metadatos de autoría y licencia del
rol, sin alterar playbooks, tareas, handlers, plantillas ni inventarios. Los
resultados de V12 no se extienden a modificaciones posteriores, y ningún
resultado se extiende a otros sistemas, versiones o configuraciones.

Las pruebas funcionales conectan con los sistemas administrados: exigen la
autorización de su propietario, un alcance definido, el inventario privado y
la habilitación explícita descrita en [security.md](security.md). Este
documento no incluye comandos para ejecutarlas.

## Tipos de comprobaciones

| Tipo | Qué comprueba | Qué no demuestra |
|---|---|---|
| A. Análisis estático | Estructura, valores y restricciones de los archivos | El comportamiento de Ansible o de los sistemas |
| B. Análisis de sintaxis | Que Ansible interpreta cada playbook y resuelve roles, imports y módulos, con --syntax-check | No ejecuta tareas |
| C. Listado de destinos | Los destinos de cada play según el inventario, con --list-hosts | No prueba la conectividad |
| D. Ejecución funcional | El estado real de los sistemas administrados, con autorización | Nada fuera de los sistemas, versiones y momento de la ejecución |
| E. Comprobaciones de seguridad | Configuración de conexiones, guardas, exclusiones y búsqueda heurística de secretos | La ausencia de riesgos |
| F. Pruebas de idempotencia | Que una nueva aplicación sobre un sistema ya configurado no registra cambios | Nada fuera de los playbooks y condiciones probados |
| G. Reconstrucción reproducible | La instalación de dependencias exactas verificadas por hash | Nada fuera del entorno en que se realiza |

A, B y C usan el inventario ficticio y no necesitan las máquinas virtuales
encendidas. El validador estático, por sí solo, no demuestra el funcionamiento
remoto, y una ejecución funcional satisfactoria no demuestra la idempotencia.

## Requisitos de validación local

- Entorno virtual .venv en la raíz del proyecto, con las dependencias de
  requirements.txt y ansible.windows 3.5.0 en .venv/collections, instalado
  según [setup.md](setup.md).
- Ejecución desde la raíz del proyecto con el Python de ese entorno.
- No se necesitan red, inventario privado, máquinas virtuales ni autorización
  operativa.

~~~sh
.venv/bin/python -B scripts/validate_static.py
.venv/bin/python -B scripts/validate_ansible.py
~~~

## Validador estático

scripts/validate_static.py lee los archivos del proyecto sin crear procesos,
usar la red ni escribir archivos. Omite .git, los entornos virtuales, las
cachés, artifacts/, backups/ e inventories/local/, y comprueba:

- Ausencia de enlaces simbólicos y YAML válido sin claves duplicadas.
- Un único ansible.cfg, con verificación de host keys, avisos de obsolescencia
  activos, formato de resultados yaml y rutas existentes.
- Inventario de ejemplo con los grupos previstos, destinos ficticios, el
  controlador fuera de los destinos y lab_execution_authorized en false.
- Variables WinRM: puerto 5986, HTTPS, NTLM, validación del certificado y
  become desactivado.
- En los siete playbooks con plays propios: destino, gather_facts desactivado
  y la guarda importada en primer lugar con la etiqueta always.
- La aserción de la guarda, la exclusión de maintenance.yml de site.yml y la
  condición propia del mantenimiento.
- Handlers existentes y permisos root:root 0644 en las tareas de plantilla.
- Ausencia de los módulos shell, command y raw y de claves con nombres
  sensibles en todos los YAML.
- Render de la plantilla para Ubuntu y Fedora con escape HTML.
- Ausencia de bloques de clave privada en los archivos que no son Markdown ni
  Python.

El número de controles depende de los archivos presentes: cada YAML suma
cuatro controles genéricos, y cada uno de los demás archivos que no son
Markdown ni Python suma uno. Si encuentra enlaces simbólicos o un YAML que no
puede analizar, se detiene antes de los controles estructurales. No analiza el
contenido de los archivos Markdown ni Python, no es un escáner universal de
secretos y no sustituye a ansible-lint ni a las pruebas funcionales.

## Validador de Ansible

scripts/validate_ansible.py localiza ansible.windows, comprueba que su
manifiesto corresponde a la identidad y la versión indicadas en
collections/requirements.yml y ejecuta, con el mismo Python, estas
comprobaciones:

| Comprobación | Número |
|---|---|
| Validador estático completo | 1 |
| Versión de Ansible | 1 |
| --syntax-check de cada playbook de playbooks/ y tests/ | 8 |
| --list-hosts de cada playbook con inventories/example/hosts.yml | 8 |
| Total | 18 |

Las comprobaciones se ejecutan con un HOME y un directorio temporal aislados,
que se eliminan al terminar, sin entrada estándar, con un límite de 60
segundos cada una y con la verificación de host keys activada. La salida
sustituye las rutas locales por marcadores genéricos. Si falla el validador
estático o la consulta de la versión, se detiene e informa de las
comprobaciones no ejecutadas. Cada archivo .yml o .yaml añadido directamente
a playbooks/, o .yml añadido a tests/, suma dos comprobaciones.

No instala paquetes, no usa el inventario privado, no habilita las guardas,
no ejecuta tareas y no conecta con los sistemas administrados.

## Resultados locales acreditados

La línea base V12 se consolidó y certificó durante la Parte 93: se comprobó la
integridad de sus 49 archivos y de sus 21 directorios de referencia frente a
su manifiesto, y ambos validadores se ejecutaron con el inventario ficticio,
sin contactar con los sistemas administrados ni acceder al inventario privado;
los dos terminaron con código 0.

| Resultado | Línea base V12 (Parte 93) |
|---|---|
| Archivos del conjunto profesional | 49 de 49 coincidentes con su manifiesto |
| Directorios de referencia | 21 de 21 presentes |
| Controles del validador estático | 156 de 156 satisfactorios |
| Archivos YAML analizados | 19 de 19 |
| Comprobaciones locales de Ansible | 18 de 18 satisfactorias |
| --syntax-check | 8 de 8 playbooks |
| --list-hosts | 8 de 8 playbooks |
| Destinos locales del escaparate | 20 de 20 válidos |
| Imágenes SVG | 7 de 7 coincidentes con su manifiesto |

Los 156 controles pertenecen a una sola de las 18 comprobaciones locales, por
lo que las cifras no deben sumarse. El recuento de controles depende de los
archivos presentes: el aumento respecto de los 146 de V9 corresponde a los
archivos incorporados después, entre ellos el escaparate y los diagramas SVG.
Durante esa validación no se ejecutaron pruebas funcionales remotas, y su
informe detallado se conserva de forma privada.

### Validación histórica de V9

La línea base V9 se acreditó durante la Parte 90: se comprobó la integridad de
sus 39 archivos frente a su manifiesto y ambos validadores se ejecutaron con
el inventario ficticio, sin contactar con los sistemas administrados ni
acceder al inventario privado; los dos terminaron con código 0.

| Resultado | Línea base V9 (Parte 90) |
|---|---|
| Archivos del conjunto profesional | 39 de 39 coincidentes con su manifiesto |
| Controles del validador estático | 146 de 146 satisfactorios |
| Archivos YAML analizados | 19 de 19 |
| Comprobaciones locales de Ansible | 18 de 18 satisfactorias |
| --syntax-check | 8 de 8 playbooks |
| --list-hosts | 8 de 8 playbooks |
| Dependencias Python verificadas por versión | 18 de 18 coincidentes |

Los 146 controles pertenecen a una sola de las 18 comprobaciones locales, la
ejecución del validador estático, por lo que las cifras no deben sumarse.
[evidence/local-validation.txt](evidence/local-validation.txt) incluye un
resumen estructurado de estos resultados, elaborado a partir de campos
explícitos del informe de aplicación de la Parte 90; el informe detallado se
conserva de forma privada. Durante esa validación no se ejecutaron pruebas
funcionales remotas.

El mismo archivo conserva, en una sección separada, la salida saneada de una
validación local histórica, anterior a la de V9, con ansible-core 2.20.5 y
Python 3.14.4: es una evidencia de aquel momento, no el registro literal de la
validación de V9. Sus listados de destinos suman 11 plays porque incluyen los
cuatro que site.yml importa de otros playbooks; los plays distintos son siete.

Limitaciones de las pruebas locales: no conectan con los sistemas ni ejecutan
tareas; --syntax-check no demuestra que las tareas funcionen, --list-hosts no
comprueba la conectividad, el validador estático no analiza el contenido de
los archivos Markdown ni Python, y la verificación de dependencias por versión
no sustituye la comprobación de hashes ni una auditoría de vulnerabilidades.
Los resultados de V9 no se extienden a modificaciones posteriores del
conjunto, que requieren una nueva validación independiente.

## Matriz de los ocho playbooks

| Playbook | Destino | Plays en el listado | Tipo | Sintaxis y destinos en V12 | Ejecución funcional |
|---|---|---|---|---|---|
| playbooks/primer_playbook.yml | ubuntu | 1 | Configuración | Satisfactorios | No acreditada |
| playbooks/playbook_multiplataforma.yaml | linux | 1 | Configuración | Satisfactorios | No acreditada |
| playbooks/playbook_con_rol.yaml | linux | 1 | Configuración | Satisfactorios | No acreditada |
| playbooks/windows_setup.yml | windows | 1 | Configuración | Satisfactorios | No acreditada |
| playbooks/site.yml | ubuntu, linux, linux, windows | 4 | Orquestación | Satisfactorios | No acreditada |
| playbooks/maintenance.yml | ubuntu | 1 | Mantenimiento | Satisfactorios | No acreditada; fuera de la regresión |
| tests/verify_linux.yml | linux | 1 | Verificación | Satisfactorios | Acreditada históricamente: 9 tareas en Ubuntu Server y 9 en Fedora Server |
| tests/verify_windows.yml | windows | 1 | Verificación | Satisfactorios | Acreditada históricamente: 5 tareas en Windows 11 |

Con el inventario de ejemplo, ubuntu corresponde a ubuntu_server, linux a
ubuntu_server y fedora_server, y windows a win11. La columna «Sintaxis y
destinos en V12» recoge el resultado de la validación local de V12, igual al
de V9, sin conexión con los sistemas. En la columna «Ejecución funcional»:

- «Acreditada históricamente» indica una regresión satisfactoria respaldada
  por registros históricos que se conservan de forma privada; el conjunto
  profesional solo incluye su resumen saneado.
- «No acreditada» indica que las evidencias disponibles para esta
  documentación no acreditan esa ejecución; no significa que el playbook no se
  haya ejecutado nunca ni que haya fallado.
- Ninguna fila recoge una operación fallida como resultado final. El único
  fallo documentado, la consulta HTTP inicial en Fedora Server, se resolvió
  antes de que la regresión se completara satisfactoriamente y se describe en
  la sección siguiente.

## Regresión funcional Linux

Resultado histórico: tests/verify_linux.yml completó sus 9 tareas en Ubuntu
Server y sus 9 tareas en Fedora Server, sin fallos, destinos inaccesibles ni
cambios. La conexión usó SSH con la identidad del servidor verificada, y las
tareas remotas se ejecutaron con elevación de privilegios, según become: true.

| Tarea | Comprobación |
|---|---|
| Guarda de autorización | Exige la habilitación explícita y rechaza localhost y las conexiones locales |
| Recopilación de facts | Solo después de la guarda |
| Distribución | Ubuntu o Fedora |
| Consulta de servicios | Estado de los servicios del sistema |
| Servicio Apache | apache2.service en Ubuntu o httpd.service en Fedora, activo y habilitado |
| Consulta de la página | /var/www/html/index.html |
| Propietario y modo | Archivo regular, propietario y grupo root y modo 0644 |
| Consulta HTTP | Respuesta 200 en la dirección ansible_host del destino, desde el controlador, sin proxy, sin seguir redirecciones y sin elevación |
| Contenido servido | Incluye el hostname, la distribución y el encabezado esperado, escapados para HTML |

Las dos últimas tareas usan no_log para no mostrar el contenido en la salida.

En Fedora Server, la consulta HTTP falló inicialmente desde el controlador. La
causa fue la configuración del firewall del sistema, y se aplicó un cambio
autorizado, limitado al acceso necesario desde el controlador. Después, la
comprobación HTTP y la regresión fueron satisfactorias. Los playbooks del
proyecto no gestionan el firewall. Este documento no recoge los detalles
operativos del cambio, y no consta que su persistencia se haya comprobado
mediante un reinicio real.

## Regresión funcional Windows

Resultado histórico: tests/verify_windows.yml completó sus 5 tareas en
Windows 11, sin fallos, destinos inaccesibles ni cambios. La conexión usó
WinRM sobre HTTPS en el puerto TCP 5986, con validación del certificado, NTLM
y una cuenta autorizada.

| Tarea | Comprobación |
|---|---|
| Guarda de autorización | La misma que en Linux |
| Consulta de la carpeta | C:\\Ansible |
| Verificación de la carpeta | Existe y es un directorio |
| Consulta del archivo | C:\\Ansible\\prueba.txt, con su SHA-256 |
| Verificación del archivo | Existe, no es un directorio y su SHA-256 coincide con el del texto esperado |

La comparación del SHA-256 exige que el contenido coincida byte a byte con el
texto que escribe windows_setup.yml. El playbook no inspecciona el listener
WinRM, el certificado ni el firewall: su conexión satisfactoria depende de que
estuvieran preparados. windows_setup.yml no aprovisiona Windows ni configura
WinRM; el acceso remoto requiere una preparación previa, descrita en
[setup.md](setup.md).

## Idempotencia y límites

Una operación es idempotente cuando aplicarla de nuevo sobre un sistema que ya
está en el estado deseado no produce cambios. Conviene distinguir:

| Concepto | Significado en este proyecto |
|---|---|
| Módulos que gestionan estado | apt, dnf, service, template, win_file y win_copy declaran un estado deseado y solo deben cambiar el sistema cuando difiere de él |
| Tareas de consulta | setup, service_facts, stat, win_stat, uri y assert no modifican la configuración |
| Ejecución con changed=0 | Ninguna tarea registró cambios en una ejecución concreta |
| Prueba de aplicación repetida | Aplicar dos veces el mismo playbook al mismo destino y obtener changed=0 en la segunda |
| Idempotencia universal | Ausencia de cambios en cualquier repetición y condición; no está demostrada |

Las 23 tareas de la regresión histórica no registraron cambios. Al ser tareas
de consulta, esto solo muestra que esas tareas de verificación no modificaron
los sistemas en aquella ejecución; no prueba la idempotencia de los playbooks
de configuración. Este conjunto no contiene evidencia de una prueba de
aplicación repetida.

Límites conocidos:

- Una tarea que renueva la caché de paquetes puede registrar cambios según la
  antigüedad de la caché.
- maintenance.yml renueva siempre la caché APT y aplica upgrade: dist; sus
  cambios dependen de las actualizaciones publicadas en los repositorios, por
  lo que no es idempotente en términos absolutos.
- Un cambio de la página notifica el reinicio de Apache, que también se
  registra como cambio.

## Validación de reproducibilidad

[setup.md](setup.md) describe tres modos de instalación: A, básica, desde los
índices con las cuatro dependencias directas fijadas; B, con los 18 artefactos
de Python verificados por SHA-256; y C, sin consultar índices, desde artefactos
locales verificados. Los tres procedimientos no se han ejecutado tal como
están documentados; sí se ha comprobado su ejemplo de comparación de
ansible.windows.

Resultado histórico de la reconstrucción aislada en macOS ARM64 con Python
3.14.4:

| Aspecto | Resultado |
|---|---|
| Dependencias Python | 18 instaladas y 18 hashes de wheels verificados |
| Entorno | 8 importaciones esenciales y pip check satisfactorios |
| ansible.windows | 3.5.0, con 608 archivos declarados en su referencia |
| Validaciones | Estática y local satisfactorias |

Resultado posterior del ejemplo de comparación de ansible.windows, ejecutado
sobre el archivo de distribución histórico y la colección instalada:

| Aspecto | Resultado |
|---|---|
| Archivo de distribución | SHA-256 verificado |
| Archivos | 610 comprobados: los 608 declarados en FILES.json, MANIFEST.json y FILES.json |
| Directorios | 321 comprobados |
| Discrepancias | Ninguna |
| Prueba negativa | Archivo sintético con un SHA-256 incorrecto rechazado |

Las cifras de 608 y 610 archivos no se contradicen: FILES.json no se incluye
a sí mismo ni a MANIFEST.json. La prueba negativa demuestra el rechazo de ese
caso, no de todos los tipos de corrupción. Ninguno de estos resultados
acredita la igualdad binaria del entorno virtual completo ni la reconstrucción
en otros sistemas, arquitecturas o versiones de Python.

## Pruebas negativas

| Prueba | Resultado | Alcance |
|---|---|---|
| Validador de Ansible | Escenarios controlados de fallo, dependencias ausentes y rutas explícitas de colecciones no válidas, rechazados con códigos de salida distintos de cero | Histórica; registros internos no incluidos en el conjunto profesional |
| Guardas de autorización | 9 escenarios: 7 rechazos esperados y 2 aceptaciones esperadas | Histórica; comprobaciones locales sintéticas, no 9 ejecuciones operativas |
| Archivo de distribución con SHA-256 incorrecto | Rechazado | Histórica; un único caso sintético |
| Exclusiones Git | 17 de 17 casos superados en un repositorio temporal | Histórica; descrita en [security.md](security.md) |

Por diseño, según la lectura del código, los validadores terminan con un código
distinto de cero ante un YAML con claves duplicadas, un parámetro de seguridad
incorrecto, un playbook inválido o un prerrequisito ausente. Las pruebas de la
tabla son históricas y sus registros no forman parte del conjunto profesional.
Las evidencias disponibles no acreditan pruebas negativas específicas del
validador estático.

Quedan pendientes de acreditar, sobre sistemas autorizados, las pruebas con una
host key SSH distinta de la verificada, con un certificado WinRM no válido para
el destino y con credenciales no autorizadas, que confirmarían el rechazo de la
conexión.

## Criterios de aceptación

Validación local:

- validate_static.py termina con código 0 y sin líneas FAIL.
- validate_ansible.py termina con código 0, informa de 0 comprobaciones
  fallidas y no deja comprobaciones sin ejecutar.
- Ambos informan de que no se han ejecutado pruebas funcionales remotas.

Verificación funcional, solo dentro de una operación autorizada:

- Autorización del propietario, alcance definido e inventario privado
  revisado; si se aplican cambios, copia o instantánea recuperable.
- Destinos comprobados previamente con --list-hosts.
- Todas las tareas de verificación satisfactorias, sin fallos ni destinos
  inaccesibles.
- Ningún cambio registrado por los playbooks de verificación, que solo
  consultan el estado.
- Salida revisada y saneada antes de conservarla como evidencia.

Idempotencia: una segunda aplicación consecutiva del mismo playbook de
configuración sobre el mismo destino, sin cambios externos entre ambas, debe
terminar sin cambios. maintenance.yml queda fuera de este criterio.

## Interpretación de resultados y códigos de salida

| Código | validate_static.py | validate_ansible.py |
|---|---|---|
| 0 | Todos los controles satisfactorios | Todas las comprobaciones satisfactorias |
| 1 | Algún control fallido o validación incompleta por una excepción | Alguna comprobación fallida, incluida una detención tras fallar el validador estático o la consulta de la versión |
| 2 | Faltan PyYAML o Jinja2 | Faltan Ansible o PyYAML; colección ausente, ambigua o incorrecta; ruta de colecciones no válida; o fallo de la infraestructura local |

validate_static.py muestra el número de archivos YAML, una línea FAIL por cada
control fallido y el total de controles y fallos. Un total inferior al
habitual junto con fallos indica una validación interrumpida.
validate_ansible.py muestra, para cada comprobación, su etiqueta, su código de
salida y la salida saneada de Ansible, y termina con el número de
comprobaciones ejecutadas y fallidas.

Un resultado satisfactorio solo acredita lo descrito en este documento, para
el estado de los archivos en el momento de la ejecución. Los mensajes de error
habituales y su solución figuran en [setup.md](setup.md).

## Evidencias y comprobaciones pendientes

| Evidencia | Disponibilidad |
|---|---|
| Registro histórico de validación local, con salida saneada | Incluido en [evidence/local-validation.txt](evidence/local-validation.txt) |
| Validación local de V12 | Cifras recogidas en este documento y en [evidence/README.md](evidence/README.md); informe detallado conservado de forma privada |
| Validación local de V9 | Resumen estructurado en [evidence/local-validation.txt](evidence/local-validation.txt) y [evidence/integrity-summary.json](evidence/integrity-summary.json); informe detallado conservado de forma privada |
| Regresión funcional, reconstrucción del entorno, auditoría heurística de secretos y exclusiones Git | Resumen saneado en [evidence/integrity-summary.json](evidence/integrity-summary.json); registros históricos detallados conservados de forma privada |
| Pruebas de las guardas, pruebas negativas del validador de Ansible y comprobación de ansible.windows | Registros históricos no incluidos en el conjunto profesional |

Pendientes:

- Validar con ambos validadores, mediante una auditoría independiente,
  cualquier modificación posterior a V12.
- Decidir, tras una revisión de privacidad, si se incorporan extractos
  saneados adicionales de los registros privados.
- Repetir la regresión funcional sobre V12 o sobre una línea base posterior.
- Registrar la aplicación de los playbooks de configuración y repetirla para
  comprobar su idempotencia.
- Acreditar, sobre sistemas autorizados, las pruebas negativas de identidad
  SSH, certificado WinRM y credenciales.
- Acreditar la persistencia del cambio de firewall de Fedora tras un reinicio
  real.
- Ejecutar los procedimientos de instalación tal como están documentados y
  reconstruir el entorno en otros sistemas y arquitecturas.
- Reconstruir desde cero los sistemas administrados.
- Acreditar una ejecución de maintenance.yml con un plan de recuperación
  aprobado.
- Incorporar integración continua y una auditoría de vulnerabilidades de las
  dependencias.

No se ha demostrado el funcionamiento simultáneo de las cinco máquinas
virtuales del proyecto académico. La revisión que originó este documento se
contrastó con el código de playbooks/, tests/ y scripts/ mediante lectura, y
su reconciliación con las evidencias de V9 se realizó del mismo modo, sin
ejecutar validadores, playbooks ni conexiones.
