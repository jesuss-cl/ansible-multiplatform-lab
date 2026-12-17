# Política de seguridad

Ansible Multiplatform Lab es un laboratorio educativo y una demostración
profesional, no un servicio en producción. Solo se mantiene el contenido actual
de la rama `main`, sin compromiso contractual de soporte ni plazos garantizados
de respuesta o resolución.

## Comunicar un problema de seguridad

Los posibles problemas de seguridad deben comunicarse en privado, antes de
difundirlos, mediante la
[notificación privada de vulnerabilidades de GitHub](https://github.com/jesuss-cl/ansible-multiplatform-lab/security/advisories/new),
que requiere una cuenta de GitHub. No debe abrirse una incidencia pública con
los detalles.

El aviso debería indicar:

- el archivo o el componente afectado;
- los pasos para reproducir el problema y su impacto;
- una propuesta de corrección, si se conoce.

## Datos que no deben publicarse

Las incidencias, los comentarios y las propuestas de cambio son públicos. No
deben incluir contraseñas, tokens, claves, inventarios reales ni otros datos
privados. Si el problema es precisamente un dato de ese tipo publicado por
error, basta con indicar su ubicación por el canal privado, sin copiarlo.

## Pruebas permitidas

Las pruebas deben limitarse a sistemas propios o expresamente autorizados por
su titular. Este proyecto no ofrece ningún sistema en línea para hacerlas: el
inventario de ejemplo es ficticio y el escaparate es una página estática.

## Alcance

Esta política cubre los archivos de este repositorio. Los problemas de Ansible,
de sus colecciones, de las demás dependencias o de GitHub deben comunicarse a
sus responsables. No hay programa de recompensas, y el proyecto no declara
certificaciones ni garantías de seguridad.

[docs/security.md](docs/security.md) describe el modelo de confianza, los
controles y los riesgos pendientes del laboratorio.
