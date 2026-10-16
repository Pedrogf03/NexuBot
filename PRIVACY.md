# Política de Privacidad

**Última actualización:** 22 de enero de 2026

## 1. Introducción
Respetamos tu privacidad y nos comprometemos a proteger los datos gestionados por **NexuBot**. Esta política explica qué información recopilamos, cómo la usamos y tus derechos, en cumplimiento con el Reglamento General de Protección de Datos (RGPD) de la Unión Europea.

## 2. Datos que Recopilamos
Para el funcionamiento técnico del Bot, almacenamos la mínima información necesaria en nuestra base de datos:

### A. Datos del Servidor (Guild)
* **ID del Servidor (Guild ID):** Identificador numérico público de Discord.
* **Preferencias:** Zona horaria seleccionada (ej: `Europe/Madrid`) e idioma preferido (ej: `es-ES`).

### B. Datos del Canal
* **ID del Canal:** Identificador numérico donde se enviarán las alertas.
* **ID de Lista TMDB:** El identificador numérico de la lista pública de series que has configurado.
* **Hora de Reporte:** La hora programada para las notificaciones.

**Importante:**
* **NO** almacenamos mensajes de usuarios, nombres de usuario, correos electrónicos ni contraseñas.
* **NO** accedemos a datos privados de los miembros del servidor.

## 3. Finalidad del Tratamiento de Datos
Los datos recopilados se utilizan exclusivamente para:
1.  Determinar cuándo enviar las notificaciones basándonos en tu zona horaria.
2.  Consultar la API de TMDB utilizando el ID de lista que proporcionaste.
3.  Enviar los mensajes al canal de Discord correcto en el idioma seleccionado.

## 4. Compartición de Datos con Terceros
El Bot interactúa con los siguientes servicios externos:
* **Discord Inc:** Para enviar mensajes y leer comandos. Discord procesa datos según su propia política de privacidad.
* **The Movie Database (TMDB):** Enviamos las IDs de las series y listas solicitadas a sus servidores para obtener la información del estreno. No enviamos información identificable del usuario a TMDB.

## 5. Retención de Datos
Los datos de configuración (Servidor y Canales) se mantienen en la base de datos mientras el Bot esté configurado en tu servidor.
* Si eliminas una configuración mediante el bot, los datos se borran inmediatamente de la tabla de canales.
* Si expulsas al Bot del servidor, los datos pueden permanecer inactivos en la base de datos hasta que se realice una limpieza manual o el Bot intente enviar un mensaje y detecte que ya no tiene acceso.

## 6. Tus Derechos (RGPD)
Como administrador del servidor, tienes derecho a:
* **Acceso:** Consultar qué configuración está guardada (usando el comando `/setup`).
* **Rectificación:** Modificar la zona horaria, idioma o listas de series en cualquier momento.
* **Supresión:** Puedes solicitar el borrado completo de los datos de tu servidor contactando con el desarrollador.

## 7. Contacto
Si tienes dudas sobre esta política de privacidad o deseas ejercer tus derechos sobre los datos, contáctanos en:
* **Discord:** Pedrogf03
* **Email:** pedrogf03@gmail.com