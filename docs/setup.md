# Instalación y reproducibilidad

Guía detallada para preparar el controlador, instalar las dependencias,
validar el proyecto sin conectar con los sistemas administrados y preparar
Ubuntu Server, Fedora Server y Windows 11 para una operación autorizada. El
[README](../README.md) resume los requisitos, la instalación básica y la
validación local.

## Estado de esta guía

| Elemento | Estado |
|---|---|
| Reconstrucción aislada del entorno Python en macOS ARM64 | Acreditada históricamente, antes de la línea base V9 |
| Regresión funcional sobre Ubuntu Server, Fedora Server y Windows 11 | Acreditada históricamente; no repetida sobre V9 ni sobre las líneas base posteriores |
| Validación local del conjunto profesional | Acreditada en la línea base V12, durante la Parte 93: 156 de 156 controles estáticos y 18 de 18 comprobaciones locales, sin conexión con los sistemas; antes, en V9, 146 de 146 controles |
| Comandos de esta guía | Redactados para nuevos usuarios; los tres procedimientos completos de instalación no se han ejecutado tal como están documentados, pero el ejemplo Python de comprobación de ansible.windows superó una prueba positiva y otra negativa |
| Preparación de los sistemas en una instalación nueva | Manual; el código no la automatiza |

Ni las evidencias históricas ni la validación local de V12 validan por sí mismas
los comandos de esta guía, cuyos procedimientos de instalación siguen
pendientes de ejecutarse tal como están redactados. Ningún paso requiere habilitar las comprobaciones de autorización del
laboratorio, y no debe conectarse con los sistemas administrados ni
modificarlos sin autorización de su propietario y de su alcance.

## Requisitos del controlador

| Requisito | Validación local | Operación autorizada |
|---|---|---|
| Sistema tipo Unix compatible con ansible-core | Sí | Sí |
| Python 3.12 o posterior, mínimo que declara ansible-core 2.20.5, con venv y pip | Sí | Sí |
| ansible-core, PyYAML y Jinja2, de requirements.txt | Sí | Sí |
| pywinrm, de requirements.txt | Se instala con el resto | Sí, para Windows |
| ansible.windows 3.5.0, de collections/requirements.yml | Sí | Sí, para Windows |
| Configuración regional UTF-8 | Sí; validate_ansible.py usa en_US.UTF-8 | Sí |
| Acceso a PyPI y Ansible Galaxy | Solo para instalar desde índices | Solo para instalar desde índices |
| Cliente SSH | No | Sí, para Linux |
| Red hacia los sistemas administrados e inventario privado | No | Sí |

El entorno de referencia es un controlador macOS ARM64 con estas versiones
exactas: Python 3.14.4, ansible-core 2.20.5, pywinrm 0.5.0, PyYAML 6.0.3,
Jinja2 3.1.6 y ansible.windows 3.5.0. No son necesariamente las últimas
publicadas, y Python 3.14.4 no es necesariamente el mínimo: la compatibilidad
la determina ansible-core 2.20.5, que declara Python 3.12 o posterior, y pip
rechaza instalarlo en un intérprete anterior. Python 3.14.4 es la única revisión
probada; otras revisiones 3.14 podrían ser compatibles con los mismos
artefactos, pero no se ha comprobado. Tampoco se han validado otros sistemas,
arquitecturas ni versiones del controlador. Windows no se admite como
controlador nativo de Ansible.

Las validaciones locales no necesitan las máquinas virtuales encendidas: usan
solo el inventario de ejemplo y no conectan con los sistemas administrados.

## Modos de instalación

| Modo | Fuente | Qué queda fijado |
|---|---|---|
| A. Instalación básica | requirements.txt e índices configurados | Las cuatro dependencias directas |
| B. Artefactos exactos | Referencia con hashes e índice de paquetes | Los 18 artefactos de Python, verificados por SHA-256 |
| C. Reconstrucción sin índices | Referencia con hashes y artefactos locales verificados | Los mismos 18 artefactos y el archivo de ansible.windows, sin consultar índices |

La instalación básica no equivale a B ni a C. B y C están concebidos para
macOS ARM64 con Python 3.14: los artefactos de la referencia se seleccionaron
con Python 3.14.4, la única revisión probada. Los comandos se ejecutan desde la
raíz del proyecto, y las rutas /ruta/absoluta/... son ejemplos que deben
sustituirse por directorios propios fuera del proyecto, con los mismos valores
en todos los bloques.

Los procedimientos que preparan, instalan o comprueban artefactos se presentan
como bloques autocontenidos para sh, bash o zsh. Cada uno se ejecuta en una
subshell con set -eu, define sus propias variables y se detiene en el primer
comando que falle, incluida cualquier comprobación de SHA-256, sin ejecutar los
siguientes. Los bloques de B y C que crean .venv se detienen si ya existe,
aunque sea un enlace simbólico, y no lo eliminan: utilice una copia limpia del
proyecto o retire manualmente el entorno anterior de forma segura. Si un
bloque se detiene después de crear .venv, el entorno queda incompleto y no
debe utilizarse.

## A. Instalación básica

Ajuste PY al intérprete compatible elegido, sin presuponer una ruta concreta de
Homebrew ni del sistema:

~~~sh
(
  set -eu
  PY=python3
  [ -f scripts/validate_ansible.py ] || {
    echo "ERROR: ejecute el bloque en el directorio principal del proyecto." >&2
    exit 1
  }
  "$PY" --version
  "$PY" -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
  .venv/bin/python -m pip check
  .venv/bin/python -c "import ansible, jinja2, winrm, yaml"
)
~~~

El entorno virtual aísla las dependencias del Python del sistema: no instale
paquetes globalmente ni ejecute pip con sudo. Los comandos usan el intérprete
del entorno de forma explícita, por lo que activarlo es opcional. No reutilice
entornos copiados de otro equipo, que contienen rutas absolutas; cree uno nuevo.

Si .venv ya existe, python -m venv lo reutiliza y conserva los paquetes que
contenga, por lo que el resultado no es una instalación limpia. Para partir de
cero, utilice una copia limpia del proyecto o retire manualmente el entorno
anterior de forma segura.

El nombre .venv es deliberado: .gitignore y validate_static.py lo excluyen, y
validate_ansible.py busca en él la colección. Un entorno situado dentro del
proyecto con un nombre no excluido sería analizado por el validador estático,
que fallaría por sus enlaces simbólicos y archivos de terceros.

requirements.txt fija ansible-core 2.20.5, pywinrm 0.5.0, PyYAML 6.0.3 y
Jinja2 3.1.6, pero pip elige las dependencias transitivas disponibles en ese
momento, que pueden diferir de la referencia: esta instalación no equivale a
una reconstrucción con hashes verificados. pip check confirma que las
dependencias declaradas por los paquetes instalados están presentes y son
compatibles; no verifica hashes ni vulnerabilidades. El último comando
comprueba que las cuatro dependencias directas se importan desde el entorno.

## Colección ansible.windows

### Instalación y localización

~~~sh
(
  set -eu
  export ANSIBLE_COLLECTIONS_PATH="$PWD/.venv/collections"
  export ANSIBLE_COLLECTIONS_SCAN_SYS_PATH=False
  .venv/bin/ansible-galaxy collection install -r collections/requirements.yml \
    -p "$ANSIBLE_COLLECTIONS_PATH"
  .venv/bin/ansible-galaxy collection list ansible.windows
)
~~~

collections/requirements.yml fija la versión 3.5.0, que ansible-galaxy instala
en .venv/collections/ansible_collections/ansible/windows. La variable
ANSIBLE_COLLECTIONS_PATH debe contener la ruta absoluta de la raíz que incluye
ansible_collections, en este caso .venv/collections. No instale la colección en
collections/ ni en otro directorio no excluido del proyecto: Git la incluiría y
el validador estático analizaría sus archivos.

ansible.cfg no define rutas de colecciones, y las variables del bloque solo se
aplican dentro de él. validate_ansible.py localiza la colección en
.venv/collections sin necesidad de ellas; otros usos de Ansible requieren
definir ANSIBLE_COLLECTIONS_PATH con esa ruta absoluta en la sesión
correspondiente. ANSIBLE_COLLECTIONS_SCAN_SYS_PATH=False impide que Ansible
cargue también colecciones instaladas como paquetes Python en sys.path, de modo
que la copia configurada sea la única fuente; conviene cuando se necesita
controlar estrictamente su procedencia.

### Selección en validate_ansible.py

El validador determina la raíz de colecciones en este orden:

1. La opción --collections-path, si se indica.
2. En su defecto, la variable ANSIBLE_COLLECTIONS_PATH, si está definida.
3. Sin ninguna de las dos, busca ansible_collections/ansible/windows en
   .venv/collections y en las rutas de sys.path del intérprete, y exige una
   única coincidencia.

En los casos 1 y 2, el valor debe ser una única ruta absoluta, sin separadores
«:». El MANIFEST.json de la colección debe ser un archivo regular, no un enlace
simbólico, situado dentro de esa raíz, y declarar ansible.windows con la versión
de collections/requirements.yml. Los procesos del validador reciben la raíz
elegida en ANSIBLE_COLLECTIONS_PATH y se ejecutan con
ANSIBLE_COLLECTIONS_SCAN_SYS_PATH=False.

### Comprobaciones de la colección

Instalar la versión 3.5.0 desde Ansible Galaxy fija la versión, pero no
demuestra que el archivo obtenido sea el acreditado. El archivo históricamente
acreditado, que no forma parte de este proyecto, es:

| Archivo | SHA-256 |
|---|---|
| ansible-windows-3.5.0.tar.gz | a9ccc618cde6865066d4ef0a25e2d1eb7b47a27ba5405e4e40263a9deacfd983 |

La guía distingue tres comprobaciones, que no son equivalentes:

| Comprobación | Qué acredita | Alcance |
|---|---|---|
| SHA-256 del archivo de distribución | Que ansible-windows-3.5.0.tar.gz coincide con el archivo acreditado | Se realiza antes de instalar y no examina la copia instalada |
| ansible-galaxy collection verify --offline | La integridad local de la copia instalada según las referencias que contiene: sus archivos frente a su FILES.json, y este frente a su MANIFEST.json | Usa los metadatos instalados, no el archivo verificado; es complementaria y no equivale a la comparación siguiente |
| Comparación con el archivo verificado | Que los archivos instalados coinciden en tipo y SHA-256 con el FILES.json del archivo verificado, y que no hay entradas no declaradas | Requiere conservar el archivo; es el tipo de comparación con el que la reconstrucción histórica acreditó 608 archivos |

El modo C incluye las tres comprobaciones; la última se describe en
«Comparación con el archivo de distribución».

## Dependencias directas y transitivas

Una dependencia directa es la que el proyecto declara en requirements.txt; una
transitiva es la que esas dependencias necesitan a su vez. Fijar las cuatro
directas no garantiza que las transitivas permanezcan idénticas entre
instalaciones. La referencia histórica verificada contiene la clausura completa
de 18 paquetes:

- Directas (4): ansible-core, jinja2, pywinrm y pyyaml. requirements.txt
  escribe jinja2 y pyyaml como Jinja2 y PyYAML; pip normaliza esos nombres.
- Transitivas (14): certifi, cffi, charset-normalizer, cryptography, idna,
  markupsafe, packaging, pycparser, pyspnego, requests, requests-ntlm,
  resolvelib, urllib3 y xmltodict.

## Referencia completa con hashes SHA-256

La referencia fija la versión y el SHA-256 de un único artefacto por paquete:
el seleccionado para macOS ARM64 con Python 3.14.4. No es un lock universal;
otras plataformas o versiones de Python pueden requerir otros wheels y otra
referencia.

~~~text
ansible-core==2.20.5 --hash=sha256:ff6ff15c6a37fda07dc7400207e17e93727b24173ca48c068b3311a50d75ecc3
certifi==2026.4.22 --hash=sha256:3cb2210c8f88ba2318d29b0388d1023c8492ff72ecdde4ebdaddbb13a31b1c4a
cffi==2.0.0 --hash=sha256:c654de545946e0db659b3400168c9ad31b5d29593291482c43e3564effbcee13
charset-normalizer==3.4.7 --hash=sha256:c36c333c39be2dbca264d7803333c896ab8fa7d4d6f0ab7edb7dfd7aea6e98c0
cryptography==48.0.0 --hash=sha256:0c558d2cdffd8f4bbb30fc7134c74d2ca9a476f830bb053074498fbc86f41ed6
idna==3.12 --hash=sha256:60ffaa1858fac94c9c124728c24fcde8160f3fb4a7f79aa8cdd33a9d1af60a67
jinja2==3.1.6 --hash=sha256:85ece4451f492d0c13c5dd7c13a64681a86afae63a5f347908daf103ce6d2f67
markupsafe==3.0.3 --hash=sha256:c47a551199eb8eb2121d4f0f15ae0f923d31350ab9280078d1e5f12b249e0026
packaging==26.1 --hash=sha256:5d9c0669c6285e491e0ced2eee587eaf67b670d94a19e94e3984a481aba6802f
pycparser==3.0 --hash=sha256:b727414169a36b7d524c1c3e31839a521725078d7b2ff038656844266160a992
pyspnego==0.12.1 --hash=sha256:7237cb47985ccf5da512106ddb2731e4f9cefec00991f76c054488eb95fb1a2d
pywinrm==0.5.0 --hash=sha256:c267046d281de613fc7c8a528cdd261564d9b99bdb7c2926221eff3263b700c8
pyyaml==6.0.3 --hash=sha256:34d5fcd24b8445fadc33f9cf348c1047101756fd760b4dacb5c3e99755703310
requests==2.33.1 --hash=sha256:4e6d1ef462f3626a1f0a0a9c42dd93c63bad33f9f1c1937509b8c5c8718ab56a
requests-ntlm==1.3.0 --hash=sha256:4c7534a7d0e482bb0928531d621be4b2c74ace437e88c5a357ceb7452d25a510
resolvelib==1.2.1 --hash=sha256:fb06b66c8da04172d9e72a21d7d06186d8919e32ae5ab5cdf5b9d920be805ac2
urllib3==2.6.3 --hash=sha256:bf272323e553dfb2e87d9bfd225ca7b0f467b919d7bbd355436d3fd37cb0acd4
xmltodict==1.0.4 --hash=sha256:a4a00d300b0e1c59fc2bfccb53d7b2e88c32f200df138a0dd2229f842497026a
~~~

Para utilizarla, guarde estas 18 líneas en un archivo local llamado
requirements-macos-arm64-py314.lock.txt, fuera del árbol del proyecto, en ASCII
o UTF-8 sin BOM, con saltos de línea LF, un salto final y sin espacios
añadidos. Puede extraerlas de esta guía y comprobar su SHA-256 antes de usarlas:

~~~sh
(
  set -eu
  REF=/ruta/absoluta/reconstruccion
  LOCK="$REF/requirements-macos-arm64-py314.lock.txt"
  LOCK_SHA256=37034a0c517721008f6d5cc6e52e79207a0f46f335fba9803b84f1202dbba652
  [ -f scripts/validate_ansible.py ] || {
    echo "ERROR: ejecute el bloque en el directorio principal del proyecto." >&2
    exit 1
  }
  if [ -e "$LOCK" ] || [ -L "$LOCK" ]; then
    echo "ERROR: la referencia ya existe; revise su origen o elija otra ruta." >&2
    exit 1
  fi
  mkdir -p "$REF"
  grep -E '^[a-z0-9-]+==[^ ]+ --hash=sha256:[0-9a-f]{64}$' docs/setup.md > "$LOCK"
  printf '%s  %s\n' "$LOCK_SHA256" "$LOCK" | shasum -a 256 -c -
)
~~~

El bloque no sobrescribe una referencia existente. Si se detiene con un error,
incluido un resultado distinto de OK en la comprobación, el archivo que haya
podido generarse no debe utilizarse; retírelo manualmente antes de repetir la
extracción. Los bloques de B y C vuelven a comprobar este SHA-256 antes de usar
la referencia. En Linux, sha256sum -c equivale a shasum -a 256 -c.

## B. Instalación de los artefactos exactos

Requiere macOS ARM64, Python 3.14, acceso a un índice de paquetes y la
referencia extraída en el apartado anterior. La revisión probada es 3.14.4;
ajuste PY a python3.14 o a la ruta del intérprete que corresponda. El bloque
comprueba la referencia, se detiene si .venv ya existe y crea un entorno nuevo:

~~~sh
(
  set -eu
  PY=python3.14
  REF=/ruta/absoluta/reconstruccion
  LOCK="$REF/requirements-macos-arm64-py314.lock.txt"
  LOCK_SHA256=37034a0c517721008f6d5cc6e52e79207a0f46f335fba9803b84f1202dbba652
  [ -f scripts/validate_ansible.py ] || {
    echo "ERROR: ejecute el bloque en el directorio principal del proyecto." >&2
    exit 1
  }
  if [ -e .venv ] || [ -L .venv ]; then
    echo "ERROR: .venv ya existe; use una copia limpia o retire el entorno manualmente." >&2
    exit 1
  fi
  printf '%s  %s\n' "$LOCK_SHA256" "$LOCK" | shasum -a 256 -c -
  "$PY" -m venv .venv
  .venv/bin/python -m pip --isolated --disable-pip-version-check --no-input \
    --no-cache-dir install --only-binary=:all: --no-deps --require-hashes \
    -r "$LOCK"
  .venv/bin/python -m pip check
  .venv/bin/python -c "import ansible, jinja2, winrm, yaml"
)
~~~

| Opción | Ámbito | Propósito |
|---|---|---|
| --isolated | Global | Según la documentación de pip, ignora las variables de entorno y la configuración de usuario de pip; puede seguir aplicando la configuración global del sistema y la del entorno virtual, por lo que no constituye un aislamiento absoluto |
| --disable-pip-version-check | Global | Evita que pip compruebe si existe una versión más reciente de sí mismo |
| --no-input | Global | Desactiva las solicitudes interactivas: si pip necesitara datos, como credenciales de un índice, falla en lugar de esperar una respuesta |
| --no-cache-dir | Global | Desactiva la caché de pip: no reutiliza artefactos almacenados ni guarda copias en la caché del usuario |
| --require-hashes | install y download | Exige versión exacta y hash en cada requisito, y rechaza cualquier artefacto cuyo SHA-256 no coincida |
| --only-binary=:all: | install y download | Admite solo wheels e impide recurrir a distribuciones de código fuente, cuya construcción ejecuta código y no corresponde a los artefactos de la referencia |
| --no-deps | install y download | No resuelve dependencias adicionales; solo es adecuado en B y C porque la referencia contiene la clausura completa verificada históricamente, y nunca se usa en A |
| --no-index | install, en C | No consulta ningún índice de paquetes |
| --find-links | install, en C | Indica el directorio local donde buscar los artefactos |

Las opciones globales preceden al subcomando install o download, como en la
reconstrucción histórica. B necesita acceso a un índice de paquetes, por
defecto PyPI. La configuración global o la del entorno virtual, que --isolated
no excluye, podría indicar otro índice; aun así, --require-hashes rechazaría
cualquier artefacto cuyo SHA-256 no figure en la referencia. Ninguna de estas
opciones aísla la red ni desactiva la verificación TLS.

pip check comprueba que las dependencias declaradas por los paquetes instalados
estén presentes y sean compatibles en este entorno; con --no-deps, detectaría
que la referencia omite alguna de ellas. Solo acredita esa coherencia: no
demuestra que la referencia sea exhaustiva en otros entornos o para
dependencias no declaradas, ni que los paquetes instalados coincidan byte a
byte con una referencia externa. Los hashes acreditan los artefactos
utilizados al instalar, no el estado posterior del entorno.

En otra plataforma o con una versión de Python distinta de 3.14, algunos wheels
universales o independientes de la plataforma podrían coincidir, pero otros
serán incompatibles o tendrán hashes distintos. pip rechazará entonces la
instalación, y ese rechazo no debe eludirse retirando hashes ni opciones de
verificación.

B no instala la colección. Instálela como indica «Colección ansible.windows»,
que fija la versión sin verificar el archivo de distribución; para verificarlo
y comparar la copia instalada, siga el modo C.

## C. Reconstrucción sin índices de paquetes

### Obtención y verificación de artefactos

Este paso previo sí consulta los índices. Debe realizarse en macOS ARM64 con
Python 3.14, desde una copia del proyecto con un entorno creado según B, para
que pip seleccione los mismos wheels. La disponibilidad futura de los
artefactos en los índices públicos no está garantizada, y la descarga no forma
parte de la instalación sin conexión. El bloque se detiene si no encuentra ese
entorno o si el directorio de artefactos ya existe:

~~~sh
(
  set -eu
  REF=/ruta/absoluta/reconstruccion
  LOCK="$REF/requirements-macos-arm64-py314.lock.txt"
  LOCK_SHA256=37034a0c517721008f6d5cc6e52e79207a0f46f335fba9803b84f1202dbba652
  ART=/ruta/absoluta/artefactos
  TARBALL="$ART/galaxy/ansible-windows-3.5.0.tar.gz"
  TARBALL_SHA256=a9ccc618cde6865066d4ef0a25e2d1eb7b47a27ba5405e4e40263a9deacfd983
  [ -f scripts/validate_ansible.py ] && [ -x .venv/bin/ansible-galaxy ] || {
    echo "ERROR: ejecute el bloque en la copia del proyecto con el entorno de B." >&2
    exit 1
  }
  if [ -e "$ART" ] || [ -L "$ART" ]; then
    echo "ERROR: el directorio de artefactos ya existe; indique uno nuevo." >&2
    exit 1
  fi
  printf '%s  %s\n' "$LOCK_SHA256" "$LOCK" | shasum -a 256 -c -
  mkdir -p "$ART/python" "$ART/galaxy"
  .venv/bin/python -m pip --isolated --disable-pip-version-check --no-input \
    --no-cache-dir download --only-binary=:all: --no-deps --require-hashes \
    -r "$LOCK" -d "$ART/python"
  .venv/bin/ansible-galaxy collection download --no-deps \
    -r collections/requirements.yml -p "$ART/galaxy"
  printf '%s  %s\n' "$TARBALL_SHA256" "$TARBALL" | shasum -a 256 -c -
)
~~~

pip download obtiene los wheels en un directorio y comprueba sus hashes sin
instalarlos; pip install, en cambio, los instala en el entorno virtual.
collection download guarda el archivo de la colección sin instalarlo, y la
última comprobación verifica su SHA-256. Conserve los artefactos fuera del
proyecto, que no los incluye.

### Instalación sin índices

Realice esta instalación en una copia limpia del proyecto, sin .venv, con los
artefactos verificados disponibles localmente; el bloque se detiene si
encuentra .venv. Comprueba la referencia y el archivo de la colección antes de
instalar nada:

~~~sh
(
  set -eu
  PY=python3.14
  REF=/ruta/absoluta/reconstruccion
  LOCK="$REF/requirements-macos-arm64-py314.lock.txt"
  LOCK_SHA256=37034a0c517721008f6d5cc6e52e79207a0f46f335fba9803b84f1202dbba652
  ART=/ruta/absoluta/artefactos
  TARBALL="$ART/galaxy/ansible-windows-3.5.0.tar.gz"
  TARBALL_SHA256=a9ccc618cde6865066d4ef0a25e2d1eb7b47a27ba5405e4e40263a9deacfd983
  [ -f scripts/validate_ansible.py ] || {
    echo "ERROR: ejecute el bloque en el directorio principal del proyecto." >&2
    exit 1
  }
  if [ -e .venv ] || [ -L .venv ]; then
    echo "ERROR: .venv ya existe; use una copia limpia o retire el entorno manualmente." >&2
    exit 1
  fi
  printf '%s  %s\n' "$LOCK_SHA256" "$LOCK" | shasum -a 256 -c -
  printf '%s  %s\n' "$TARBALL_SHA256" "$TARBALL" | shasum -a 256 -c -
  "$PY" -m venv .venv
  .venv/bin/python -m pip --isolated --disable-pip-version-check --no-input \
    --no-cache-dir install --no-index --find-links "$ART/python" \
    --only-binary=:all: --no-deps --require-hashes -r "$LOCK"
  .venv/bin/python -m pip check
  .venv/bin/python -c "import ansible, jinja2, winrm, yaml"
  export ANSIBLE_COLLECTIONS_PATH="$PWD/.venv/collections"
  export ANSIBLE_COLLECTIONS_SCAN_SYS_PATH=False
  .venv/bin/ansible-galaxy collection install --offline --no-deps \
    -p "$ANSIBLE_COLLECTIONS_PATH" "$TARBALL"
  .venv/bin/ansible-galaxy collection verify --offline ansible.windows
)
~~~

La instalación de pip reproduce las opciones de la reconstrucción
históricamente acreditada: las globales --isolated,
--disable-pip-version-check, --no-input y --no-cache-dir, seguidas del
subcomando install con --no-index, --find-links, --only-binary=:all:,
--no-deps y --require-hashes. Su finalidad se resume en la tabla del modo B.

collection install --offline instala desde el archivo local sin contactar con
servidores de distribución, y --no-deps evita resolver dependencias de otras
colecciones: la distribución examinada históricamente no declaraba ninguna. Si
una versión distinta las declarara, el procedimiento debería revisarse.
collection verify --offline es una comprobación complementaria de alcance
limitado, descrita en «Comprobaciones de la colección».

Las opciones --no-index y --offline solo impiden que pip y ansible-galaxy
consulten índices o servidores; no equivalen a un sandbox de red ni bloquean
otras conexiones del sistema o de otros procesos. Un aislamiento real exige
controles del sistema o del entorno de ejecución. En ningún modo desactive la
verificación TLS, ignore errores de certificado ni utilice índices o servidores
de paquetes no confiables.

### Comparación con el archivo de distribución

El modo C se completa cuando, además, la copia instalada coincide con el
archivo verificado. Este ejemplo de solo lectura, que se ejecuta desde la raíz
del proyecto con el Python del entorno, realiza esa comparación:

- Comprueba el SHA-256 del archivo de distribución y lo lee una sola vez, en
  memoria, sin extraerlo.
- Lee MANIFEST.json y FILES.json directamente del archivo, comprueba la
  identidad y la versión de la colección y verifica FILES.json con la
  referencia de MANIFEST.json.
- Rechaza rutas absolutas, componentes vacíos, «.» o «..», y rutas duplicadas.
- Exige que cada archivo instalado sea un archivo regular, no un enlace
  simbólico, con el SHA-256 declarado; que los directorios sean directorios
  reales, y que no haya entradas no declaradas.
- Informa del número de elementos comprobados y de cada discrepancia, y termina
  con un código distinto de cero ante cualquier error.

~~~sh
(
  set -eu
  ART=/ruta/absoluta/artefactos
  .venv/bin/python -I -B - "$ART/galaxy/ansible-windows-3.5.0.tar.gz" \
    "$PWD/.venv/collections" <<'PY'
import hashlib
import io
import json
import os
import stat
import sys
import tarfile

ARCHIVE_SHA256 = (
    "a9ccc618cde6865066d4ef0a25e2d1eb7b47a27ba5405e4e40263a9deacfd983")
IDENTITY = {"namespace": "ansible", "name": "windows", "version": "3.5.0"}
METADATA = ("MANIFEST.json", "FILES.json")
LIMIT = 64 * 1024 * 1024
HEX = set("0123456789abcdef")


class Problem(Exception):
    pass


def check(condition, message):
    if not condition:
        raise Problem(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_regular(path, keep=False):
    before = os.lstat(path)
    check(stat.S_ISREG(before.st_mode), "no es un archivo regular")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        after = os.fstat(handle.fileno())
        same = (after.st_dev, after.st_ino) == (before.st_dev, before.st_ino)
        check(stat.S_ISREG(after.st_mode) and same,
              "archivo sustituido durante la lectura")
        digest, chunks, size = hashlib.sha256(), [], 0
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
            size += len(chunk)
            if keep:
                check(size <= LIMIT, "archivo demasiado grande")
                chunks.append(chunk)
    return digest.hexdigest(), b"".join(chunks)


def archive_metadata(path):
    digest, data = read_regular(path, keep=True)
    check(digest == ARCHIVE_SHA256, "SHA-256 inesperado")
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        members = archive.getmembers()
        metadata = {}
        for name in METADATA:
            found = [m for m in members if m.name == name]
            check(len(found) == 1 and found[0].isreg()
                  and found[0].size <= LIMIT,
                  name + " ausente, duplicado o no regular")
            metadata[name] = archive.extractfile(found[0]).read()
    return metadata


def expected_entries(metadata):
    manifest = json.loads(metadata["MANIFEST.json"].decode("utf-8"))
    listing = json.loads(metadata["FILES.json"].decode("utf-8"))
    info = manifest["collection_info"]
    check(all(info[key] == value for key, value in IDENTITY.items()),
          "identidad o version inesperada")
    ref = manifest["file_manifest_file"]
    check(ref["name"] == "FILES.json" and ref["chksum_type"] == "sha256"
          and ref["chksum_sha256"] == sha256(metadata["FILES.json"]),
          "FILES.json no coincide con MANIFEST.json")
    expected = {name: ("file", sha256(data))
                for name, data in metadata.items()}
    for entry in listing["files"]:
        name, ftype = entry["name"], entry["ftype"]
        check(isinstance(name, str), "nombre no valido")
        if name == "." and ftype == "dir":
            continue
        parts = name.split("/")
        check(not name.startswith("/") and "\x00" not in name
              and all(part not in ("", ".", "..") for part in parts),
              "ruta no valida: " + repr(name))
        check(name not in expected, "ruta duplicada: " + repr(name))
        if ftype == "dir":
            expected[name] = ("dir", None)
            continue
        value = entry["chksum_sha256"]
        check(ftype == "file" and entry["chksum_type"] == "sha256"
              and isinstance(value, str) and len(value) == 64
              and set(value) <= HEX,
              "entrada no valida: " + repr(name))
        expected[name] = ("file", value)
    return expected


def main():
    try:
        _, archive_path, root = sys.argv
    except ValueError:
        sys.exit("Uso: python - ARCHIVO.tar.gz RAIZ_DE_COLECCIONES")
    try:
        expected = expected_entries(archive_metadata(archive_path))
    except (Problem, OSError, EOFError, ValueError, KeyError, TypeError,
            tarfile.TarError) as error:
        sys.exit("FAIL: archivo de distribucion: " + str(error))
    collection = root
    for part in ("ansible_collections", "ansible", "windows"):
        collection = os.path.join(collection, part)
        try:
            check(stat.S_ISDIR(os.lstat(collection).st_mode),
                  "no es un directorio real")
        except (Problem, OSError) as error:
            sys.exit("FAIL: " + collection + ": " + str(error))
    problems, counts = [], {"file": 0, "dir": 0}
    for name in sorted(expected):
        kind, value = expected[name]
        parts = name.split("/")
        counts[kind] += 1
        try:
            for depth in range(1, len(parts)):
                parent = os.path.join(collection, *parts[:depth])
                check(stat.S_ISDIR(os.lstat(parent).st_mode),
                      "directorio intermedio no valido")
            path = os.path.join(collection, *parts)
            if kind == "dir":
                check(stat.S_ISDIR(os.lstat(path).st_mode),
                      "no es un directorio real")
            else:
                check(read_regular(path)[0] == value, "SHA-256 distinto")
        except (Problem, OSError) as error:
            problems.append(name + ": " + str(error))
    for current, dirs, files in os.walk(
            collection, onerror=lambda error: problems.append(str(error))):
        for item in dirs + files:
            full = os.path.join(current, item)
            relative = os.path.relpath(full, collection)
            if relative not in expected:
                problems.append(relative + ": entrada no declarada")
    for problem in problems:
        print("DISCREPANCIA: " + problem)
    print("Comprobados: %d archivos (incluidos MANIFEST.json y FILES.json)"
          " y %d directorios; discrepancias: %d"
          % (counts["file"], counts["dir"], len(problems)))
    sys.exit(1 if problems else 0)


main()
PY
)
~~~

El ejemplo no instala ni modifica archivos: -B evita escribir bytecode, -I
ignora las variables de entorno de Python y no añade el directorio actual a la
ruta de importación, y el archivo de distribución se lee en memoria. Ejecútelo
inmediatamente después de la instalación: cualquier archivo añadido después a
la colección, por ejemplo por otras herramientas, se notificaría como no
declarado. Un enlace simbólico legítimo dentro de la colección también se
notificaría, para su revisión manual. El ejemplo se ejecutó satisfactoriamente
sobre el archivo histórico de distribución y la colección instalada: comprobó
610 archivos, incluidos MANIFEST.json y FILES.json, y 321 directorios, sin
discrepancias. También rechazó un archivo sintético con un SHA-256 incorrecto.

## Validación local

~~~sh
.venv/bin/python -B scripts/validate_static.py
.venv/bin/python -B scripts/validate_ansible.py
~~~

Para fijar explícitamente la raíz de colecciones, sin depender de su
descubrimiento:

~~~sh
.venv/bin/python -B scripts/validate_ansible.py --collections-path "$PWD/.venv/collections"
~~~

| Validador | Comprueba | Límites |
|---|---|---|
| scripts/validate_static.py | YAML sin claves duplicadas; configuración única y verificación de host keys; inventario de ejemplo con destinos ficticios y autorización desactivada; parámetros WinRM; destinos, guardas y facts de cada play; mantenimiento separado; handlers y permisos; ausencia de comandos arbitrarios, campos sensibles y claves privadas; render y escape de la plantilla | No crea procesos, no usa la red ni escribe archivos; no es un escáner universal de secretos |
| scripts/validate_ansible.py | Ejecuta el validador estático, ansible --version y, en los ocho playbooks, --syntax-check y --list-hosts con inventories/example/hosts.yml, en un HOME y un directorio temporal aislados que elimina al terminar | No instala paquetes, no usa el inventario privado, no ejecuta tareas ni conecta con los sistemas |

Ambos devuelven 0 sin fallos, 1 si falla alguna comprobación y 2 cuando falta
un prerrequisito: PyYAML o Jinja2 en validate_static.py; Ansible, PyYAML o una
colección válida en validate_ansible.py, que también devuelve 2 ante un fallo
de la infraestructura local. Cuando completan su análisis, ambos muestran la
línea «Remote functional tests: NOT RUN».
[local-validation.txt](evidence/local-validation.txt) conserva una salida
saneada registrada históricamente, que no es el registro literal de la
validación de V9, y, en una sección separada, el resumen estructurado de esa
validación, realizada durante la Parte 90.

El recuento de controles estáticos depende de los archivos presentes. Guarde la
referencia, los artefactos y cualquier archivo auxiliar fuera del proyecto: un
archivo adicional altera el recuento o puede provocar fallos.

| Modo | Qué hace | Conecta con los sistemas |
|---|---|---|
| --syntax-check | Analiza el playbook y resuelve imports, roles y módulos | No |
| --list-hosts | Muestra los destinos que seleccionaría cada play con el inventario indicado | No |
| Ejecución operativa | Ejecuta las tareas y consulta o modifica el estado real | Sí; requiere autorización, inventario privado y credenciales |

Los validadores no habilitan las comprobaciones de autorización ni necesitan
hacerlo. El inventario de ejemplo no debe utilizarse para operar, y esta guía
no incluye comandos de ejecución operativa; las pruebas funcionales y su
autorización se tratan en [testing.md](testing.md).

### Mensajes de los validadores

| Mensaje | Causa y acción |
|---|---|
| FAIL: faltan PyYAML/Jinja2; no se instala nada. | validate_static.py se ejecutó con un Python sin sus dependencias; use .venv/bin/python |
| FAIL: faltan Ansible o PyYAML en este Python. | validate_ansible.py se ejecutó fuera del entorno; use .venv/bin/python |
| FAIL: Coleccion ausente o ambigua. Use --collections-path. | Colección no instalada o encontrada en varias rutas; instálela en .venv/collections o indique su raíz |
| FAIL: Indique una unica ruta absoluta de colecciones. | Ruta relativa, vacía o múltiple; indique la ruta absoluta de .venv/collections |
| FAIL: Identidad o version incorrecta de ansible.windows. | La versión instalada no coincide con collections/requirements.yml |

## Resultados históricos de reproducibilidad

Antes de la línea base V9 se acreditó una reconstrucción aislada del
entorno técnico, con estos resultados registrados:

| Aspecto | Resultado histórico |
|---|---|
| Entorno | Entorno virtual nuevo, Python 3.14.4 y macOS ARM64 |
| Dependencias Python | 18 instaladas sin índices desde artefactos locales, con las opciones de pip que refleja el modo C; 18 hashes de wheels verificados |
| Comprobaciones del entorno | 8 importaciones esenciales y pip check satisfactorios |
| ansible.windows | 3.5.0 instalada desde el archivo local con --offline y --no-deps; 608 archivos verificados mediante comparación con el archivo de distribución |
| Validación estática | 146 controles satisfactorios; 19 archivos YAML validados |
| Validación local de Ansible | 18 comprobaciones satisfactorias, con 8 --syntax-check y 8 --list-hosts |
| Efectos | Entorno temporal eliminado, proyecto profesional original preservado y ningún playbook operativo ejecutado |

Estos resultados muestran que los 18 artefactos de la referencia y la colección
pudieron instalarse y verificarse en ese entorno, y que las validaciones
locales se superaron. No acreditan la igualdad binaria del entorno virtual
completo, el funcionamiento contra los sistemas administrados, la
reconstrucción de las máquinas virtuales o de sus servicios desde cero ni la
ausencia de vulnerabilidades. Esta guía no repite esas pruebas, sus comandos no
son el registro literal de aquella reconstrucción y los registros detallados se
conservan de forma privada; [evidence/README.md](evidence/README.md) recoge un
resumen saneado.

Las validaciones locales posteriores, la de V9 durante la Parte 90 y la de
V12 durante la Parte 93, son independientes de esta reconstrucción: ambas
ejecutaron los validadores, y la de V9 verificó además por versión las 18
dependencias Python, pero ninguna acredita por sí misma una nueva
reconstrucción con hashes ni la ejecución de los procedimientos de esta guía.

## Inventario de ejemplo e inventario privado

inventories/example/hosts.yml es el inventario profesional de ejemplo y el
predeterminado de ansible.cfg. Sus destinos son ficticios: ubuntu_server
(192.0.2.10) y fedora_server (192.0.2.11), en el rango de documentación
TEST-NET, y win11 (win11.lab.example), en el dominio reservado .example.
inventories/example/group_vars/all.yml mantiene lab_execution_authorized:
false, y lab_maintenance_authorized no está definida, por lo que
maintenance.yml la trata como falsa. Sirve para validar, no para operar.

La ubicación prevista del inventario operativo en una copia de trabajo es
inventories/local/, excluida por .gitignore y por validate_static.py; ningún
validador la utiliza. Para prepararlo, copie inventories/example en
inventories/local y cambie allí exclusivamente:

- Direcciones o nombres reales, una vez comprobados.
- Usuarios de automatización del laboratorio.
- Parámetros locales de identidad y confianza.
- Variables de secretos cifradas, si se decide usar Vault.

Mantenga lab_execution_authorized: false y no establezca
lab_maintenance_authorized como verdadera: la habilitación corresponde a cada
operación autorizada y no debe quedar persistente en el inventario. No coloque
datos reales en el ejemplo. Restrinja a 0700 el directorio privado y a 0600 los
archivos que contengan secretos sin cifrar, y evite conservarlos. La exclusión
mediante .gitignore no sustituye un almacenamiento seguro ni la auditoría
previa a cualquier publicación, y no protege un archivo que ya estuviera
versionado.

ansible.cfg debe seguir apuntando al inventario de ejemplo. Ejecute desde la
raíz del proyecto, seleccione el inventario privado de forma explícita con la
opción -i inventories/local/hosts.yml y compruebe antes los destinos con
--list-hosts. Si el entorno define ANSIBLE_CONFIG, debe apuntar al ansible.cfg
del proyecto; no mantenga una segunda configuración bajo playbooks.

## Preparación de Ubuntu Server y Fedora Server

El código no instala los sistemas ni configura su acceso remoto. Antes de una
operación autorizada, cada sistema Linux necesita:

- Sistema operativo instalado, con distribución, versión exacta y ciclo de
  soporte vigente identificados.
- Conectividad desde el controlador y servicio SSH disponible.
- Identidad del servidor comprobada: la huella de su host key se verifica por
  un canal independiente antes de aceptarla. No desactive host_key_checking ni
  la comprobación estricta de claves de SSH.
- Python en el sistema remoto cuando los módulos lo requieran, con las
  dependencias de los módulos apt o dnf; ansible.cfg descubre el intérprete con
  interpreter_python = auto.
- Cuenta de automatización autorizada, con una clave SSH individual,
  preferiblemente protegida por passphrase y agente; no copie claves privadas
  al proyecto.
- Elevación sudo aprobada cuando sea necesaria, solicitada con
  --ask-become-pass si procede y sin reglas NOPASSWD amplias.
- Repositorios de paquetes accesibles cuando se autorice instalar o actualizar,
  con un backend dnf o dnf5 compatible en Fedora.
- Reglas de firewall limitadas a lo necesario: SSH desde el controlador y, para
  verificar Apache, HTTP desde el controlador. No desactive globalmente el
  firewall ni SELinux.
- Revisión de la página existente antes de sobrescribir
  /var/www/html/index.html.

## Preparación de Windows 11

windows_setup.yml no configura WinRM: presupone un acceso remoto ya preparado y
solo crea C:\\Ansible y su archivo de prueba. La preparación manual comprende:

- Windows instalado, con edición, arquitectura y versión identificadas.
- PowerShell disponible; Windows 11 incorpora Windows PowerShell.
- WinRM con un listener HTTPS en el puerto TCP 5986, el definido en
  inventories/example/group_vars/windows.yml.
- Certificado válido para el nombre o la dirección de ansible_host, con una
  cadena en la que confíe el entorno Python del controlador. Con una CA
  privada, configure su cadena con la opción compatible de pywinrm, como
  ansible_winrm_ca_trust_path, en las variables locales.
- Cuenta local de automatización con los permisos necesarios para las
  operaciones concretas; el inventario mantiene become desactivado.
- Regla de firewall para el puerto 5986 limitada a la red de administración.
- Credencial solicitada con --ask-pass al ejecutar de forma aislada el play
  Windows, o cifrada con Vault en el inventario local; nunca en -e, en otros
  argumentos ni en el historial. No reutilice automáticamente una contraseña
  común en todos los sistemas mediante el punto de entrada combinado.
- pywinrm y ansible.windows instalados en el controlador según esta guía.

El laboratorio histórico usó NTLM sobre HTTPS con validación de certificado.
Es una elección de laboratorio, no el mecanismo preferible para cualquier
entorno: en dominios de Active Directory suele preferirse Kerberos, y cambiar
el transporte obliga a revisar las variables de grupo y a repetir las
validaciones. No habilite conexiones WinRM sin cifrar ni desactive la
validación del certificado.

## Red y virtualización

El código no crea máquinas virtuales ni configura adaptadores, NAT, bridge,
firewall o discos. Quien opere el laboratorio debe confirmar la conectividad y
el alcance, y disponer de una instantánea o copia recuperable antes de
modificar los sistemas. Con memoria limitada, conviene probar inicialmente una
máquina virtual cada vez.

## Portabilidad y limitaciones

- La reconstrucción estricta solo se ha acreditado en macOS ARM64 con Python
  3.14.4; otras revisiones de Python 3.14 podrían ser compatibles, pero no se
  han comprobado.
- Los hashes corresponden a los artefactos seleccionados para ese entorno. En
  otras arquitecturas, sistemas o versiones de Python distintas de 3.14,
  algunos wheels universales o independientes de la plataforma podrían
  coincidir, pero otros serán incompatibles o tendrán hashes distintos; esos
  entornos necesitan otra referencia.
- El conjunto profesional actual no incluye los wheels ni el archivo de
  distribución de ansible.windows.
- La disponibilidad futura de las dependencias externas no está garantizada.
- La referencia no fija ni verifica el intérprete Python, pip ni las
  herramientas del sistema.
- La reconstrucción no ha acreditado la ausencia de vulnerabilidades en las
  dependencias.
- Los validadores locales no sustituyen las pruebas funcionales.
- No se ha comprobado una reconstrucción integral de todos los sistemas desde
  cero.
- Esta guía necesita una revisión independiente de sus instrucciones y de las
  evidencias publicables antes de considerarse un procedimiento acreditado.
