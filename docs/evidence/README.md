# Evidencias

Este directorio reúne evidencias saneadas del laboratorio y sirve de índice
para interpretarlas. Ninguna sustituye a una prueba funcional, a una auditoría
previa a la publicación ni a la autorización del propietario. Las evidencias
proceden de momentos distintos y no deben combinarse como si correspondieran
a una única ejecución. La clasificación completa de las pruebas figura en
[testing.md](../testing.md) y los controles de seguridad, en
[security.md](../security.md).

«Vn» identifica las líneas base internas sucesivas del conjunto profesional,
cada una verificada frente a su propio manifiesto, y «Parte N», la etapa de
desarrollo en la que se obtuvo cada resultado.

## Archivos

| Archivo | Contenido | Procedencia |
|---|---|---|
| [local-validation.txt](local-validation.txt) | Registro saneado de una validación local histórica, conservado sin cambios, y, en una sección separada, el resumen estructurado de la validación local de la línea base V9 | Salida de los validadores con las rutas del entorno sustituidas por marcadores; el resumen procede de campos explícitos del informe de aplicación de la Parte 90 |
| [integrity-summary.json](integrity-summary.json) | Campos originales de la auditoría histórica de integridad del original académico y apartados posteriores sobre la integridad y la validación local de V9, la reconstrucción, la regresión funcional, la auditoría heurística, las exclusiones Git y las limitaciones | Auditoría histórica y resumen estructurado de resultados de V9 e históricos; sus campos de estado describen la situación en la fecha de su elaboración |

## Validación local de la línea base V12

Durante la Parte 93 se consolidó y certificó la línea base V12 con el
inventario ficticio, sin conexión con los sistemas administrados ni acceso al
inventario privado:

- 49 de 49 archivos profesionales coincidentes con el manifiesto de V12 y 21
  de 21 directorios de referencia presentes.
- 156 de 156 controles del validador estático y 19 de 19 archivos YAML.
- 18 de 18 comprobaciones locales de Ansible, con 8 --syntax-check y 8
  --list-hosts.
- 20 de 20 destinos locales del escaparate válidos y 7 de 7 imágenes SVG
  coincidentes con el manifiesto.
- Código de salida 0 en ambos validadores.

Los 156 controles forman parte de una de las 18 comprobaciones y no se suman
a ellas. Sobre V12 no se ejecutaron pruebas funcionales remotas; su informe
detallado se conserva de forma privada y este directorio no incluye un
registro de esa validación.

## Validación local histórica de la línea base V9

Durante la Parte 90 se acreditó la línea base V9 con el inventario ficticio,
sin conexión con los sistemas administrados ni acceso al inventario privado:

- 39 de 39 archivos profesionales coincidentes con el manifiesto de V9.
- 146 de 146 controles del validador estático y 19 de 19 archivos YAML.
- 18 de 18 comprobaciones locales de Ansible, con 8 --syntax-check y 8
  --list-hosts.
- 18 de 18 dependencias Python verificadas por versión.
- Código de salida 0 en ambos validadores.

Los 146 controles forman parte de una de las 18 comprobaciones y no se suman a
ellas. Durante esa validación no se ejecutaron pruebas funcionales remotas, y
sus resultados no se extienden a modificaciones posteriores del conjunto.

## Resultados históricos

| Resultado | Origen | Límite |
|---|---|---|
| Original académico sin cambios frente a su manifiesto inicial privado de 1747 entradas, con 1497 archivos regulares, y copia de respaldo coincidente | Auditoría histórica de la fase de profesionalización | No describe el conjunto profesional de V9 |
| Regresión funcional de 23 tareas de verificación: 9 en Ubuntu Server, 9 en Fedora Server y 5 en Windows 11. La consulta HTTP inicial hacia Fedora Server falló por una restricción del firewall, resuelta con un cambio autorizado y limitado | Partes 76 y 77 | Comprobó el estado resultante; no repetida sobre V9 ni sobre las líneas base posteriores, ni equivalente a un aprovisionamiento completo |
| Reconstrucción aislada en macOS ARM64 con Python 3.14.4: 18 dependencias Python instaladas desde artefactos verificados y 608 archivos declarados de ansible.windows 3.5.0 verificados criptográficamente | Parte 78 | Solo ese entorno; no acredita los procedimientos de instalación tal como están redactados |
| Auditoría heurística de secretos sin candidatos detectados | Parte 81 | No garantiza la ausencia de secretos ni acredita la rotación de credenciales históricas |
| Exclusiones Git: 17 de 17 casos superados | Parte 82 | Repositorio temporal; no audita el índice ni el historial de un repositorio real |
| Recuperación preventiva del conjunto profesional tras un error de entrada/salida del almacenamiento externo, con sus 39 archivos verificados | Parte 89 | Causa no confirmada; salud física del soporte no certificada |
| Los nueve bloques shell del [manual de diagnóstico](../troubleshooting.md) superaron 27 comprobaciones sintácticas con sh, bash y zsh | Comprobación histórica | Sintaxis, no ejecución; los dos ejemplos PowerShell no se han validado con su intérprete |

## Procedencia

- Resultados de V12: tomados del informe privado de consolidación de la
  Parte 93.
- Resultados de V9: tomados de campos explícitos del informe de aplicación de
  la Parte 90.
- Resultados históricos: resumen elaborado a partir de informes anteriores,
  cuyos hashes se contrastaron localmente durante la preparación de la Parte
  91. No es una nueva ejecución ni una extracción automática de todos los
  campos originales.
- Campos originales de integrity-summary.json: auditoría histórica,
  conservada con sus valores. Sus campos de estado, como la autorización de
  publicación, la licencia o la revisión de credenciales pendientes, describen
  la situación en la fecha de su elaboración y no se actualizan: la licencia
  vigente figura en [LICENSE.md](../../LICENSE.md), y el tratamiento de las
  credenciales históricas, en [security.md](../security.md).

Los registros detallados originales se conservan de forma privada. Un resumen
no equivale a un registro literal: selecciona y contextualiza resultados,
omite la salida original y no permite reproducir ni auditar cada detalle sin
acceso a esos registros. Solo la primera sección de local-validation.txt es
salida de los validadores, saneada.

## Información excluida por privacidad

No se incluyen registros completos sin revisar, rutas absolutas personales,
directorios internos de ejecución, direcciones IP operativas, nombres reales
de usuarios y equipos, credenciales, tokens, claves privadas, identificadores
de volúmenes, dispositivos o ejecuciones, el manifiesto privado del original
académico ni los detalles operativos de las reglas de firewall. Se conservan
los alias ficticios ubuntu_server, fedora_server y win11, las direcciones
TEST-NET y el dominio .example del inventario de ejemplo. Las versiones de
software y los hashes de referencia autorizados son referencias técnicas, no
secretos.

## Interpretación

- Una evidencia estática no equivale a una funcional: los validadores analizan
  archivos, sintaxis y destinos con el inventario ficticio, sin conectar con
  los sistemas ni ejecutar tareas.
- Una verificación del estado resultante no acredita una aplicación completa
  de los playbooks de configuración ni su idempotencia.
- Un hash acredita que un archivo o artefacto coincide con una referencia; no
  garantiza que sea fiable, seguro ni libre de vulnerabilidades.

## Comprobaciones pendientes

- Validación independiente de cualquier modificación posterior a V12.
- Nueva regresión funcional, prueba de idempotencia con aplicación repetida y
  pruebas negativas de identidad SSH, certificado WinRM y credenciales.
- Reconstrucción de los invitados desde cero y persistencia del cambio de
  firewall de Fedora Server tras un reinicio real.
- Ejecución de los procedimientos de instalación tal como están documentados.
- Integración continua y auditoría de vulnerabilidades de las dependencias.
- Validación de los diagramas Mermaid con un analizador y de los ejemplos
  PowerShell con su intérprete.
- Rotación de las credenciales históricas antes de reutilizar, reactivar o
  exponer los sistemas del laboratorio; auditoría de secretos y datos
  operativos del conjunto final y del índice y el historial de cualquier
  repositorio Git que lo aloje, y autorización explícita de publicación,
  según [publication.md](../publication.md).

## Nuevas evidencias

Los futuros resultados en VM deben añadirse con versiones, alcance, fecha y
revisión de privacidad. Un resultado estático PASS no es un resultado operativo.
