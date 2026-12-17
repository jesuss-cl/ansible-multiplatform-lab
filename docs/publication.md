# Preparación de la publicación

Guía breve para preparar y revisar la publicación del conjunto profesional
ansible-multiplatform-lab. Complementa las condiciones de
[security.md](security.md) y el índice de [evidencias](evidence/README.md).

## Estado de referencia

El conjunto se distribuye bajo la licencia MIT, con Jesús Cantos López como
titular; el texto completo figura en [LICENSE.md](../LICENSE.md). La línea
base V12 se consolidó y certificó durante la Parte 93 mediante validación
local: 49 de 49 archivos coincidentes con su manifiesto, 156 de 156 controles
estáticos y 18 de 18 comprobaciones locales, sin conexión con los sistemas
administrados. Antes de V9, una regresión funcional histórica completó 23
tareas de verificación sobre Ubuntu Server, Fedora Server y Windows 11, y no
se ha repetido sobre las líneas base posteriores. Ninguno de esos resultados
autoriza por sí mismo una publicación. El proyecto no se presenta como
validado funcionalmente sobre las líneas base recientes, seguro para
producción ni compatible con cinco invitados.

## Publicación en GitHub

La línea base V14 se publicó el 16 de diciembre de 2026, con la autorización
explícita del titular, en el repositorio público
[jesuss-cl/ansible-multiplatform-lab](https://github.com/jesuss-cl/ansible-multiplatform-lab).
Una descarga independiente, sin credenciales, coincidió byte a byte con los 49
archivos certificados.

La revisión siguiente, V15, mejora la presentación sin cambiar el código de
automatización: destaca el escaparate en el README, añade una
[política de seguridad](../SECURITY.md), actualiza el diagrama 6 y las
exclusiones de Git, y prepara la publicación web.

El escaparate permite conocer el proyecto desde el navegador, sin clonar el
repositorio ni instalar nada. Es una página estática y documental, sin conexión
con los sistemas administrados. Su publicación web está preparada para GitHub
Pages con estas condiciones:

- Origen en la carpeta `/docs` de la rama `main`, sin compilación ni flujos de
  trabajo propios; `docs/.nojekyll` evita el procesamiento de Jekyll.
- Entrada en <https://jesuss-cl.github.io/ansible-multiplatform-lab/>, que
  dirige al escaparate, en `/showcase/`.
- Documentos, licencia y código enlazados en GitHub, que da formato al
  Markdown; GitHub Pages solo sirve el contenido de `/docs`.
- Cabeceras HTTP definidas por GitHub; la página solo declara su política de
  seguridad de contenidos mediante una etiqueta meta.

Todo el contenido de `/docs` queda accesible desde esa dirección, por lo que la
revisión previa debe abarcar la carpeta completa. Después de cada despliegue
conviene comprobar la respuesta HTTPS, la redirección, los recursos y los
enlaces.

## Comprobaciones antes de cada publicación

1. Mantener el original académico y sus respaldos en una ubicación privada
   independiente, fuera de cualquier repositorio.
2. Confirmar que LICENSE.md, los metadatos del rol y la documentación
   mantienen coherentes la licencia y la atribución.
3. Comprobar que las credenciales históricas no forman parte del conjunto ni
   se reutilizan, y rotarlas antes de reutilizar, reactivar o exponer los
   sistemas del laboratorio.
4. Repetir las pruebas operativas autorizadas sobre la línea base que vaya a
   publicarse, o presentar la regresión funcional existente como histórica,
   sin atribuirse resultados no obtenidos.
5. Revisar la documentación, las evidencias, las capturas, las rutas, los
   nombres y los inventarios del conjunto que vaya a publicarse.
6. Validar localmente su línea base con ambos validadores.
7. Preparar el repositorio desde una copia limpia y verificada, a partir de
   una lista explícita de archivos y con autorización del titular, y revisar
   el listado preparado.
8. Confirmar las exclusiones mediante git check-ignore.
9. Auditar secretos y datos operativos del conjunto final y revisar el índice
   y el historial de Git antes de configurar cualquier remoto.
10. Obtener la autorización explícita del titular para publicar.

No basta con que .gitignore exista: complementa la lista explícita, pero no la
sustituye. Los 17 casos de exclusión superados históricamente en un
repositorio temporal de prueba no sustituyen la revisión de los archivos
preparados para cada commit.

## Evidencias históricas y pendientes

[evidence/README.md](evidence/README.md) indexa los resúmenes saneados
disponibles: las validaciones locales de V9 y V12, la regresión funcional
histórica, la reconstrucción del entorno, la auditoría heurística de secretos
y las pruebas de exclusiones Git. Sus registros detallados se conservan de
forma privada y no deben publicarse sin una revisión de privacidad.

Siguen pendientes, entre otras evidencias: resultados de primera y segunda
aplicación de los playbooks de configuración, una nueva comprobación del
servicio, la respuesta HTTP, la carpeta y el checksum de Windows sobre la
línea base que se publique, las versiones de los invitados y la fecha de cada
prueba. No incluir la memoria académica o capturas antiguas sin revisar sus
datos.

## Descripción breve

Laboratorio Ansible para Ubuntu, Fedora y Windows desde macOS, derivado de un
TFG de ASIR, con rol Apache, validación local y procedimientos de
verificación.
