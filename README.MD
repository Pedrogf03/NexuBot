# 📡 NexuBot

<div align="center">

**Tu nexo con el entretenimiento.**
Notificaciones automáticas de TV y Anime sincronizadas con tu zona horaria.

[🔗 **Invitar al Servidor**](https://discord.com/oauth2/authorize?client_id=1458185675269607696&permissions=84992&integration_type=0&scope=bot+applications.commands) · [🆘 **Soporte**](https://discord.gg/KpGz5wUbPA)

</div>

---

## 👋 ¿Qué es NexuBot?

**NexuBot** es la herramienta definitiva para mantener a tu comunidad de Discord al día. Conecta listas públicas de **The Movie Database (TMDB)** con tus canales de texto para enviar alertas automáticas sobre nuevos episodios de series y animes.

### ¿Por qué NexuBot?
A diferencia de otros bots, NexuBot es **inteligente con el tiempo**:
* 🕒 **Zona Horaria Real:** Detecta cuándo sale el episodio en su país de origen (Japón, EE.UU.) y calcula si ya es ese día en **tu** país.
* 🌍 **Multi-idioma:** Disponible completamente en Español e Inglés.
* 📺 **Universal:** Funciona tanto para **Anime** (Simulcast) como para series de TV occidentales (*HBO, Netflix, Disney+*).

---

## 🚀 Cómo Empezar

Usar NexuBot es extremadamente sencillo. Todo se gestiona a través de un único comando maestro.

### 1. Comando `/setup`

Al ejecutar este comando por primera vez, el bot te guiará por un asistente de configuración visual.

#### Paso 1: Configuración del Servidor 🌍
Lo primero es decirle al bot dónde estás. Esto asegura que las notificaciones lleguen el día correcto.
* **Idioma:** Selecciona si quieres que el bot hable en Español o Inglés.
* **Zona Horaria:** Elige la zona horaria de tu servidor (ej. `Europe/Madrid`, `America/Mexico_City`, `America/Argentina/Buenos_Aires`).

#### Paso 2: Gestión de Canales 📺
Una vez configurado el servidor, verás un panel de control. Selecciona en el menú desplegable el canal de texto donde quieres activar las alertas.

Se abrirá un formulario pidiendo dos datos:
1.  **ID de Lista TMDB:** El número identificador de una lista pública de TMDB.
2.  **Hora del Reporte:** A qué hora (de tu servidor) quieres recibir el resumen diario (ej: `17:00`).

---

## 📋 ¿Cómo conseguir una ID de Lista TMDB?

NexuBot funciona leyendo listas creadas en [The Movie Database](https://www.themoviedb.org/). Puedes usar listas creadas por otros o crear las tuyas propias.

1. Ve a [TMDB](https://www.themoviedb.org/) y crea una cuenta (es gratis).
2. Crea una lista nueva y añade las series o animes que quieras seguir.
3. Asegúrate de que la lista sea **Pública**.
4. Copia el número que aparece en la URL de tu lista.

> **Ejemplo:**
> Si la URL es `https://www.themoviedb.org/list/8259746`
> El ID que debes poner en el bot es: **8259746**

<!-- ---

## 📸 Capturas

| Configuración Global | Configuración de Canal | Notificación Diaria |
|:---:|:---:|:---:|
| *Elige idioma y zona horaria* | *Vincula una lista al canal* | *Recibe tu cartelera* |
| ![Setup 1](https://via.placeholder.com/250x150?text=Menu+Global) | ![Setup 2](https://via.placeholder.com/250x150?text=Menu+Canal) | ![Report](https://via.placeholder.com/250x300?text=Ejemplo+Notificacion) |

--- -->

## ❓ Preguntas Frecuentes

**¿Por qué no me llegó notificación hoy?**
El bot solo notifica si **hoy** hay un episodio nuevo en las series de tu lista. Si no hay estrenos, el bot se mantiene en silencio para no molestar.

**¿Puedo configurar varios canales?**
¡Sí! Puedes tener un canal para `#anime` con una lista de animes japoneses y otro canal para `#series` con una lista de TV occidental, cada uno con su propia hora de aviso.

**¿Qué pasa si una serie se retrasa?**
NexuBot sincroniza los datos diariamente con TMDB. Si la fecha de emisión cambia en la base de datos oficial, el bot actualizará su aviso automáticamente.

---

<div align="center">

**Hecho con ❤️ para comunidades de TV y Anime**
*Datos provistos por The Movie Database (TMDB)*

</div>