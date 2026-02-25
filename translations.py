"""
Diccionario de traducciones para PCSpecs GUI
"""

TRANSLATIONS = {
    "es": {
        # Ventana y títulos
        "window_title": "PCSpecs by @mikenagarian",
        "main_title": "Recopilador de Especificaciones del PC by @mikenagarian",
        "main_subtitle": "Se realizará la captura completa de hardware y software del sistema",
        
        # Estado de administrador
        "admin_enabled": "🛡️ Ejecutándose como Administrador",
        "admin_disabled": "⚠️ Requiere Permisos de Administrador",
        "request_admin": "🔓 Solicitar Permiso",
        
        # Input de nombre
        "name_label": "Nombre:",
        "name_placeholder": "Ej: Cliente_01, PC_Oficina, Laptop_Javier",
        
        # Estado
        "status_label": "Estado:",
        "status_waiting": "⏳ Esperando...",
        "status_collecting": "🟡 Estado: Recolectando datos...",
        "status_completed": "✅ Estado: Recolección completada",
        "status_error": "❌ Error al guardar",
        "status_name_required": "❌ Estado: Debes ingresar un nombre",
        
        # Barras de progreso
        "component_progress": "Componente actual",
        "total_progress": "Progreso total",
        
        # Botones
        "start_button": "▶ INICIAR",
        "language_es": "Español",
        "language_en": "English",
        
        # Componentes
        "generating_file": "  → Generando archivo...",
        "file_saved": "  ✓ Guardado en:",
        "file_error": "  ✗ Error: No se pudo guardar el archivo",
    },
    "en": {
        # Window and titles
        "window_title": "PCSpecs by @mikenagarian",
        "main_title": "PC Specifications Collector by @mikenagarian",
        "main_subtitle": "Complete capture of system hardware and software specifications",
        
        # Admin status
        "admin_enabled": "🛡️ Running as Administrator",
        "admin_disabled": "⚠️ Administrator Permissions Required",
        "request_admin": "🔓 Request Permission",
        
        # Name input
        "name_label": "Name:",
        "name_placeholder": "Ex: Client_01, Office_PC, John_Laptop",
        
        # Status
        "status_label": "Status:",
        "status_waiting": "⏳ Waiting...",
        "status_collecting": "🟡 Status: Collecting data...",
        "status_completed": "✅ Status: Collection completed",
        "status_error": "❌ Error saving",
        "status_name_required": "❌ Status: You must enter a name",
        
        # Progress bars
        "component_progress": "Current component",
        "total_progress": "Total progress",
        
        # Buttons
        "start_button": "▶ START",
        "language_es": "Español",
        "language_en": "English",
        
        # Components
        "generating_file": "  → Generating file...",
        "file_saved": "  ✓ Saved to:",
        "file_error": "  ✗ Error: Could not save file",
    }
}

def get_text(language, key):
    """Obtiene el texto traducido para una clave específica"""
    return TRANSLATIONS.get(language, TRANSLATIONS["es"]).get(key, key)
