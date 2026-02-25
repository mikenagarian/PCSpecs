import sys
import json
import ctypes
import os
import subprocess
import time
from datetime import datetime
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, QPushButton, QLineEdit, QComboBox
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtGui import QFont, QColor, QIcon
from data_collector import DataCollector
from translations import TRANSLATIONS, get_text

def ensure_admin():
    try:
        if ctypes.windll.shell32.IsUserAnAdmin():
            return
    except:
        pass

    ctypes.windll.shell32.ShellExecuteW(
        None,
        "runas",
        sys.executable,
        " ".join([f'"{arg}"' for arg in sys.argv]),
        None,
        1
    )
    sys.exit()

def is_admin_now():
    """Verifica si está corriendo como administrador."""
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except:
        return False

class WorkerThread(QThread):
    progress = pyqtSignal(str, int, int)  # label, current_step, total_steps
    finished = pyqtSignal(dict)

    def run(self):
        collector = DataCollector()
        data = collector.collect_all_data(self.progress.emit)
        self.finished.emit(data)

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.language = "es"  # Idioma por defecto
        
        self.setWindowTitle(get_text(self.language, "window_title"))
        self.setGeometry(100, 100, 850, 680)
        self.setFixedSize(850, 680)  # No redimensionable
        
        # Establecer icono de la ventana
        icon_path = os.path.join(os.path.dirname(__file__), 'logo.ico')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # Estilos CSS
        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e2e;
                color: #e0e0e0;
                font-family: 'Segoe UI', Arial;
            }
            QLabel {
                color: #e0e0e0;
            }
            QComboBox {
                background-color: #2a2a3e;
                color: #e0e0e0;
                border: 2px solid #3d3d5c;
                border-radius: 5px;
                padding: 5px;
                font-size: 11px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QProgressBar {
                border: 2px solid #3d3d5c;
                border-radius: 8px;
                background-color: #2a2a3e;
                text-align: center;
                color: #ffffff;
                height: 25px;
            }
            QProgressBar::chunk {
                background-color: #008cff;
                border-radius: 6px;
            }
            QPushButton {
                background-color: #0099ff;
                color: white;
                border: none;
                border-radius: 10px;
                font-weight: bold;
                padding: 15px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #0080cc;
            }
            QPushButton:pressed {
                background-color: #0066aa;
            }
            QPushButton:disabled {
                background-color: #555555;
                color: #999999;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(40, 20, 40, 40)

        # ============ MENÚ DE IDIOMA (ARRIBA) ============
        language_layout = QHBoxLayout()
        language_layout.setSpacing(10)
        language_layout.addStretch()
        
        language_label = QLabel("🌐")
        language_label_font = QFont("Segoe UI", 10)
        language_label.setFont(language_label_font)
        language_layout.addWidget(language_label)
        
        self.language_combo = QComboBox()
        self.language_combo.addItem("Español", "es")
        self.language_combo.addItem("English", "en")
        self.language_combo.setCurrentIndex(0)
        self.language_combo.setMaximumWidth(120)
        self.language_combo.currentIndexChanged.connect(self.change_language)
        language_layout.addWidget(self.language_combo)
        
        main_layout.addLayout(language_layout)

        # ============ ENCABEZADO ============
        header_layout = QVBoxLayout()
        header_layout.setSpacing(5)
        
        self.title = QLabel(get_text(self.language, "main_title"))
        title_font = QFont("Segoe UI", 20, QFont.Weight.Bold)
        self.title.setFont(title_font)
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(self.title)
        
        self.subtitle = QLabel(get_text(self.language, "main_subtitle"))
        subtitle_font = QFont("Segoe UI", 11)
        subtitle_font.setItalic(True)
        self.subtitle.setFont(subtitle_font)
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle.setStyleSheet("color: #a0a0a0;")
        header_layout.addWidget(self.subtitle)
        
        # Indicador de permisos de administrador
        admin_text = get_text(self.language, "admin_enabled") if is_admin_now() else get_text(self.language, "admin_disabled")
        admin_color = "#00ff00" if is_admin_now() else "#ffaa00"
        self.admin_label = QLabel(admin_text)
        admin_label_font = QFont("Segoe UI", 10)
        self.admin_label.setFont(admin_label_font)
        self.admin_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.admin_label.setStyleSheet(f"color: {admin_color};")
        header_layout.addWidget(self.admin_label)
        
        # Botón para solicitar permisos (solo visible si no es admin)
        if not is_admin_now():
            self.request_admin_button = QPushButton(get_text(self.language, "request_admin"))
            self.request_admin_button.setMaximumWidth(300)
            request_admin_button_font = QFont("Segoe UI", 10)
            self.request_admin_button.setFont(request_admin_button_font)
            self.request_admin_button.clicked.connect(self.request_admin_permission)
            header_layout.addWidget(self.request_admin_button, alignment=Qt.AlignmentFlag.AlignCenter)
        
        main_layout.addLayout(header_layout)

        # ============ SEPARADOR ============
        separator1 = QLabel("━" * 80)
        separator1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        separator1.setStyleSheet("color: #3d3d5c;")
        main_layout.addWidget(separator1)

        # ============ STATUS ============
        self.status_label = QLabel("🔴 " + get_text(self.language, "status_waiting"))
        status_font = QFont("Segoe UI", 12)
        self.status_label.setFont(status_font)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #ffaa00;")
        main_layout.addWidget(self.status_label)

        # ============ BARRA DE PROGRESO POR COMPONENTE ============
        self.param_label_widget = QLabel("▶ " + get_text(self.language, "component_progress") + ":")
        param_label_font = QFont("Segoe UI", 11, QFont.Weight.Bold)
        self.param_label_widget.setFont(param_label_font)
        main_layout.addWidget(self.param_label_widget)
        
        self.param_progress = QProgressBar()
        self.param_progress.setRange(0, 100)
        self.param_progress.setValue(0)
        self.param_progress.setMinimumHeight(30)
        main_layout.addWidget(self.param_progress)

        # Etiqueta para mostrar qué componente se está procesando
        self.component_label = QLabel("")
        component_font = QFont("Segoe UI", 10)
        component_font.setItalic(True)
        self.component_label.setFont(component_font)
        self.component_label.setStyleSheet("color: #00d4ff;")
        main_layout.addWidget(self.component_label)

        # ============ SEPARADOR ============
        separator2 = QLabel("━" * 80)
        separator2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        separator2.setStyleSheet("color: #3d3d5c;")
        main_layout.addWidget(separator2)

        # ============ BARRA DE PROGRESO TOTAL ============
        self.total_label_widget = QLabel("⚙ " + get_text(self.language, "total_progress") + ":")
        total_label_font = QFont("Segoe UI", 11, QFont.Weight.Bold)
        self.total_label_widget.setFont(total_label_font)
        main_layout.addWidget(self.total_label_widget)
        
        self.total_progress = QProgressBar()
        self.total_progress.setRange(0, 100)
        self.total_progress.setValue(0)
        self.total_progress.setMinimumHeight(30)
        main_layout.addWidget(self.total_progress)

        # ============ BOTÓN DE INICIO ============
        button_layout = QVBoxLayout()
        button_layout.setSpacing(15)
        
        # Input para nombre (alineado a izquierda)
        name_layout = QHBoxLayout()
        name_layout.setSpacing(10)
        name_layout.setContentsMargins(0, 0, 0, 0)
        self.name_label = QLabel(get_text(self.language, "name_label"))
        name_label_font = QFont("Segoe UI", 11)
        self.name_label.setFont(name_label_font)
        name_layout.addWidget(self.name_label)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(get_text(self.language, "name_placeholder"))
        self.name_input.setMaximumWidth(300)
        name_layout.addWidget(self.name_input)
        name_layout.addStretch()
        button_layout.addLayout(name_layout)
        
        # Fila con botón alineado a derecha
        button_row = QHBoxLayout()
        button_row.setSpacing(10)
        button_row.addStretch()  # Espacio a la izquierda
        
        self.start_button = QPushButton(get_text(self.language, "start_button"))
        self.start_button.setMinimumHeight(45)
        self.start_button.setMaximumWidth(200)
        self.start_button.setCursor(Qt.CursorShape.PointingHandCursor)
        button_font = QFont("Segoe UI", 12, QFont.Weight.Bold)
        self.start_button.setFont(button_font)
        self.start_button.clicked.connect(self.start_collection)
        # Desactivar si no es admin
        if not is_admin_now():
            self.start_button.setEnabled(False)
        button_row.addWidget(self.start_button)
        
        button_layout.addLayout(button_row)
        
        
        main_layout.addLayout(button_layout)

        main_layout.addStretch()

        self.setLayout(main_layout)
        self.worker = None
        self.current_component = None
        self.total_components = 16  # Total de componentes a procesar
        self.components_completed = 0

    def change_language(self):
        """Cambia el idioma de la interfaz"""
        self.language = self.language_combo.currentData()
        
        # Actualizar todos los textos
        self.setWindowTitle(get_text(self.language, "window_title"))
        self.title.setText(get_text(self.language, "main_title"))
        self.subtitle.setText(get_text(self.language, "main_subtitle"))
        
        admin_text = get_text(self.language, "admin_enabled") if is_admin_now() else get_text(self.language, "admin_disabled")
        self.admin_label.setText(admin_text)
        
        if hasattr(self, 'request_admin_button'):
            self.request_admin_button.setText(get_text(self.language, "request_admin"))
        
        self.status_label.setText("🔴 " + get_text(self.language, "status_waiting"))
        self.param_label_widget.setText("▶ " + get_text(self.language, "component_progress") + ":")
        self.total_label_widget.setText("⚙ " + get_text(self.language, "total_progress") + ":")
        self.name_label.setText(get_text(self.language, "name_label"))
        self.name_input.setPlaceholderText(get_text(self.language, "name_placeholder"))
        self.start_button.setText(get_text(self.language, "start_button"))

    def start_collection(self):
        # Validar que el nombre no esté vacío
        name = self.name_input.text().strip()
        if not name:
            self.status_label.setText("❌ " + get_text(self.language, "status_name_required"))
            self.status_label.setStyleSheet("color: #ff5555;")
            return
        
        self.start_button.setEnabled(False)
        self.status_label.setText("🟡 " + get_text(self.language, "status_collecting"))
        self.status_label.setStyleSheet("color: #ffdd00;")
        self.component_label.setText("")
        self.param_progress.setValue(0)
        self.total_progress.setValue(0)
        
        # Reiniciar contadores de progreso
        self.current_component = None
        self.components_completed = 0
        
        self.worker = WorkerThread()
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()

    def update_progress(self, label, current_step, total_steps):
        component_name = label.replace("Obteniendo ", "").replace("obteniendo ", "")
        
        # Detectar cambio de componente
        if self.current_component != component_name:
            # Si hay un componente anterior, significa que se completó
            if self.current_component is not None:
                self.components_completed += 1
            
            self.current_component = component_name
            self.component_label.setText(f"  → {component_name}")
        
        # ==============================
        # BARRA SUPERIOR (0-100 del componente actual)
        # ==============================
        param_percent = int((current_step / total_steps) * 100)
        self.param_progress.setValue(param_percent)
        
        # ==============================
        # BARRA INFERIOR (progreso total acumulado)
        # Componentes completados + progreso del actual
        # ==============================
        total_percent = int(((self.components_completed + current_step / total_steps) / self.total_components) * 100)
        self.total_progress.setValue(total_percent)

    def format_data_to_txt(self, data):
        """Formatea los datos en un texto estructurado similar a WinRAR."""
        txt = "=" * 75 + "\n"
        txt += "     ESPECIFICACIONES COMPLETAS DEL SISTEMA\n"
        txt += f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        txt += f"Permisos: {'Administrador' if is_admin_now() else 'Usuario Estándar'}\n"
        txt += "=" * 75 + "\n\n"

        section_order = [
            "obteniendo_información_del_sistema",
            "obteniendo_motherboard",
            "obteniendo_cpu",
            "obteniendo_ram",
            "obteniendo_gpu",
            "obteniendo_discos",
            "obteniendo_bios",
            "obteniendo_so",
            "obteniendo_red",
            "obteniendo_dispositivos_audio",
            "obteniendo_dispositivos_usb",
            "obteniendo_información_batería",
            "obteniendo_drivers",
            "obteniendo_información_seguridad",
            "obteniendo_programas_instalados",
            "obteniendo_licencia"
        ]

        for key in section_order:
            if key in data:
                section_name = key.replace("obteniendo_", "").upper()
                txt += "\n" + "=" * 75 + "\n"
                txt += f"[ {section_name} ]\n"
                txt += "=" * 75 + "\n\n"
                
                value = data[key]
                txt += self._format_value(value)
                txt += "\n"

        txt += "\n" + "=" * 75 + "\n"
        txt += "Script by @mikenagarian - Python Edition\n"
        txt += "=" * 75 + "\n"

        return txt

    def _format_value(self, value, indent=0):
        """Formatea recursivamente valores para legibilidad."""
        prefix = "  " * indent
        
        if isinstance(value, dict):
            lines = []
            for k, v in value.items():
                if isinstance(v, (dict, list)):
                    lines.append(f"{prefix}{k}:")
                    lines.append(self._format_value(v, indent + 1))
                else:
                    lines.append(f"{prefix}{k}: {v}")
            return "\n".join(lines)
        
        elif isinstance(value, list):
            lines = []
            for i, item in enumerate(value, 1):
                if isinstance(item, dict):
                    # Para listas de diccionarios (programas, drivers, etc), formatear sin "Item X"
                    for k, v in item.items():
                        if isinstance(v, (dict, list)):
                            lines.append(f"{prefix}{k}:")
                            lines.append(self._format_value(v, indent + 1))
                        else:
                            lines.append(f"{prefix}{k}: {v}")
                    lines.append("")  # Espacio entre items
                else:
                    lines.append(f"{prefix}{i}. {item}")
            return "\n".join(lines).rstrip()
        
        else:
            return f"{prefix}{value}"

    def on_finished(self, data):
        self.status_label.setText("✅ " + get_text(self.language, "status_completed"))
        self.status_label.setStyleSheet("color: #00ff00;")
        self.component_label.setText("  → " + get_text(self.language, "generating_file"))
        self.param_progress.setValue(100)
        self.total_progress.setValue(100)
        
        # Generar nombre del archivo con timestamp (hhmmss) y nombre
        name = self.name_input.text().strip()
        timestamp = datetime.now().strftime("%H%M%S")
        filename = f"Especificaciones_{name}_{timestamp}.txt"
        
        # Para .exe compilado, sys.executable apunta al .exe
        # Para script Python, también funciona correctamente
        exe_dir = os.path.dirname(sys.executable)
        
        # Intentar guardar en el mismo directorio que el ejecutable/script
        possible_dirs = [
            exe_dir,  # Directorio del .exe o script
            os.path.expanduser("~\\Desktop"),  # Escritorio
            os.path.expanduser("~\\Documents"),  # Documentos
            os.path.expanduser("~")  # Home
        ]
        
        filepath = None
        txt_content = self.format_data_to_txt(data)
        
        for dir_path in possible_dirs:
            try:
                if not os.path.exists(dir_path):
                    os.makedirs(dir_path, exist_ok=True)
                
                full_path = os.path.join(dir_path, filename)
                with open(full_path, "w", encoding="utf-8") as f:
                    f.write(txt_content)
                filepath = full_path
                break  # Éxito, salir del loop
            except Exception as e:
                continue  # Intentar siguiente directorio
        
        if filepath:
            self.component_label.setText(f"  ✓ " + get_text(self.language, "file_saved") + " {filepath}")
        else:
            self.component_label.setText("  ✗ " + get_text(self.language, "file_error"))
            self.status_label.setText("❌ " + get_text(self.language, "status_error"))
            self.status_label.setStyleSheet("color: #ff5555;")
        self.start_button.setEnabled(True)

    def request_admin_permission(self):
        """Solicita permisos de administrador al sistema."""
        try:
            if ctypes.windll.shell32.IsUserAnAdmin():
                # Ya tiene permisos
                return
        except:
            pass
        
        # Intenta elevar permisos usando UAC
        ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",
            sys.executable,
            " ".join([f'"{arg}"' for arg in sys.argv]),
            None,
            1
        )
        
        # Espera a que se abra la nueva instancia y luego cierra esta
        time.sleep(2)
        sys.exit()

if __name__ == "__main__":
    # Aquí simplemente verificamos si tenemos permisos para feedback al usuario
    ensure_admin()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())