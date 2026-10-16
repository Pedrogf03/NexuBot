from typing import Any

class Translator:
    STRINGS = {
        'es-ES': {
            'title': "📅 Cartelera ({date})",
            'found': "Encontrados **{count}** episodios:",
            'season_ep': "T{season}E{episode}",
            'jp_suffix': " (🇯🇵 JP)",
            'footer': "Datos provistos por TMDB",
            
            'setup_global_title': "Configuración del Servidor",
            'setup_global_desc': "Antes de configurar los canales, establece las preferencias generales para este servidor.\n\n🌎 **Idioma:** Afecta a los mensajes del bot.\n🕒 **Zona Horaria:** Afecta a cuándo se enviarán los reportes.",
            'setup_placeholder_lang': "Selecciona el Idioma / Select Language",
            'setup_placeholder_tz': "Selecciona la Zona Horaria del Servidor",
            'setup_btn_save': "Guardar y Continuar",
            'setup_error_no_tz': "❌ Por favor, selecciona una zona horaria antes de continuar.",
            'setup_saved_global': "✅ Configuración global guardada. Ahora configura los canales.",

            'setup_menu_title': "⚙️ Gestión de Canales",
            'setup_active_channels': "**Canales Configurados:**\n",
            'setup_no_configs': "ℹ️ No hay canales configurados todavía.",
            'setup_menu_footer': "Selecciona un canal del menú para activar o editar sus avisos.",
            'setup_channel_deleted': "ID: {id} (Canal borrado)",
            'setup_placeholder_channel': "Selecciona un canal para configurar...",
            'setup_option_desc': "Configurar avisos en este canal",

            'modal_title': "Configurar Canal #{name}",
            'modal_list_label': "ID de Lista TMDB (Pública)",
            'modal_list_placeholder': "Ej: 8259746",
            'modal_time_label': "Hora del Reporte (HH:MM)",
            'modal_time_placeholder': "Ej: 15:00 (Hora de tu servidor)",
            
            'error_invalid_time': "❌ Formato de hora inválido. Usa HH:MM (24h).",
            'error_channel_not_found': "❌ El canal seleccionado ya no existe.",
            'success_title': "✅ Canal Configurado",
            'success_desc': "Los avisos llegarán a **{channel}** a las **{time}**.",
            'success_list_id': "Lista TMDB: {list_id}"
        },
        'en-US': {
            'title': "📅 Schedule ({date})",
            'found': "Found **{count}** episodes:",
            'season_ep': "S{season}E{episode}",
            'jp_suffix': " (🇯🇵 JP)",
            'footer': "Data provided by TMDB",
            
            'setup_global_title': "Server Configuration",
            'setup_global_desc': "Before configuring channels, set the general preferences for this server.\n\n🌎 **Language:** Affects bot messages.\n🕒 **Timezone:** Affects when reports are sent.",
            'setup_placeholder_lang': "Select Language",
            'setup_placeholder_tz': "Select Server Timezone",
            'setup_btn_save': "Save & Continue",
            'setup_error_no_tz': "❌ Please select a timezone before continuing.",
            'setup_saved_global': "✅ Global settings saved. Now configure your channels.",

            'setup_menu_title': "⚙️ Channel Management",
            'setup_active_channels': "**Configured Channels:**\n",
            'setup_no_configs': "ℹ️ No channels configured yet.",
            'setup_menu_footer': "Select a channel from the menu below to enable or edit alerts.",
            'setup_channel_deleted': "ID: {id} (Channel deleted)",
            'setup_placeholder_channel': "Select a channel to configure...",
            'setup_option_desc': "Configure alerts for this channel",

            'modal_title': "Configure Channel #{name}",
            'modal_list_label': "TMDB List ID (Public)",
            'modal_list_placeholder': "Ex: 8259746",
            'modal_time_label': "Report Time (HH:MM)",
            'modal_time_placeholder': "Ex: 15:00 (Your server time)",
            
            'error_invalid_time': "❌ Invalid time format. Use HH:MM (24h).",
            'error_channel_not_found': "❌ The selected channel no longer exists.",
            'success_title': "✅ Channel Configured",
            'success_desc': "Alerts will be sent to **{channel}** at **{time}**.",
            'success_list_id': "TMDB List: {list_id}"
        }
    }

    @classmethod
    def get(cls, iso_code: str, key: str, **kwargs: Any) -> str:
        target_lang = 'es-ES' if (iso_code or '').startswith('es') else 'en-US'
        template = cls.STRINGS.get(target_lang, {}).get(key, cls.STRINGS['en-US'].get(key, key))
        try:
            return template.format(**kwargs)
        except KeyError:
            return template