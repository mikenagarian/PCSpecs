# 📊 PCSpecs - Recopilador de Especificaciones del PC

Aplicación Windows que captura especificaciones completas del sistema en un archivo de texto formateado. Recolecta información detallada de hardware, software, seguridad y configuración del PC de forma remota sin necesidad de instalación.

---

## ✨ ¿Qué hace?

PCSpecs es una herramienta de auditoría de hardware que ejecuta un análisis completo de tu PC y genera un reporte detallado en texto plano.

### Funcionalidad principal:

1. **Escanea 16 componentes del sistema** en segundos
2. **Genera un archivo TXT** con toda la información formateada profesionalmente
3. **Usa datos del BIOS** para detectar tipos de RAM, discos, etc.
4. **Interfaz gráfica moderna** con barras de progreso en tiempo real
5. **Requiere permisos de administrador** para acceso completo a hardware

---

## 📋 ¿Qué información recolecta?

### Hardware:
- **Motherboard**: Fabricante, modelo, serial, versión
- **CPU**: Modelo, cores físicos/lógicos, frecuencia, caché L2/L3, uso %
- **RAM**: Total, usado, libre, tipo DDR exacto (DDR3/DDR4/DDR5), módulos con capacidades
- **GPU**: Tarjetas gráficas, VRAM, tipo (Discrete/Integrated), driver
- **Discos**: Físicos (SSD/HDD, interface SATA/NVMe) + particiones con uso
- **BIOS**: Versión, Secure Boot, TPM 2.0

### Software y Sistema:
- **Windows**: Versión, build, arquitectura, uptime, timezone
- **Red**: Hostname, IPs locales/públicas, adaptadores, DNS, gateways
- **Drivers**: Display, Audio, Network, USB, Chipset (versiones y fechas)
- **Programas**: Primeros 20 instalados con versiones
- **Audio**: Dispositivos de sonido
- **USB**: Hubs y dispositivos conectados
- **Batería**: Estado (si es laptop)
- **Seguridad**: Windows Defender (protección real-time, última exploración), Firewall, exclusiones
- **Licencia**: Status de licencia Windows

---

## 🎯 ¿Para qué sirve?

### Casos de uso:

- **Auditoría de equipos**: Verificar especificaciones reales antes de mantenimiento
- **Inventario IT**: Documentar hardware de múltiples PCs en uniformidad
- **Diagnóstico**: Verificar qué hardware tienen las máquinas clientes
- **Reportes técnicos**: Generar documentación para soporte multi-PC
- **Control de calidad**: Confirmar que equipos cumplen especificaciones

---

## 💡 ¿Cómo funciona?

1. Ejecutas la aplicación (`PCSpecs.exe`)
2. Ingresas un nombre para identificar el PC (ej: "Cliente_01", "PC_Oficina")
3. Haces clic en "INICIAR"
4. Esperas a que complete el escaneo (~30-60 segundos)
5. Se genera automáticamente `Especificaciones_{nombre}_{hora}.txt`
6. Archivo listo para consultar, enviar por email, o archivar

---

## 🌐 Soporte Multilingüe

PCSpecs incluye soporte completo para **Español** e **Inglés** con interfaz dinámica.

### Características:

- **Selector de idioma** en la parte superior de la interfaz (dropdown 🌐)
- **Cambio instantáneo** sin necesidad de reiniciar
- **Todos los elementos en español o inglés**:
  - Títulos y etiquetas
  - Mensajes de estado
  - Nombres de componentes
  - Textos de botones
  - Mensajes de error y confirmación

### Cómo cambiar idioma:

1. La interfaz inicia por defecto en **Español**
2. Haz clic en el dropdown de idioma (esquina superior derecha)
3. Selecciona **Español** o **English**
4. Todos los textos se actualizan automáticamente

---

## 🔍 ¿Qué datos son exactos?

### Sin adivinanzas:

**RAM**: 
- Obtiene `SMBIOSMemoryType` directamente del BIOS
- Mapeo simple: `24 → DDR3`, `26 → DDR4`, `34 → DDR5`
- Velocidad y capacidad = datos reales de módulos

**Discos**:
- Obtiene `MediaType` del BIOS = SSD o HDD exacto
- Obtiene `BusType` del BIOS = SATA, NVMe, SCSI exacto
- No usa nombres (evita confusiones)

**Hardware restante**:
- CPU, GPU, motherboard = datos de fabricante
- Network = conforme a adaptadores reales
- Software = registry de Windows

---

## 📄 Ejemplo de salida

```
===========================================================================
     ESPECIFICACIONES COMPLETAS DEL SISTEMA
Generado: 2026-02-20 14:35:47
Permisos: Administrador
===========================================================================

===========================================================================
[ INFORMACIÓN_DEL_SISTEMA ]
===========================================================================

ComputerName: VALHALLA
UserName: valhalla\sconnargie
ProcessorCount: 12
PhysicalCoreCount: 6
StandbyMemory: 16.32 GB

===========================================================================
[ RAM ]
===========================================================================

TotalRAM: 31.87 GB
UsedRAM: 15.54 GB
FreeRAM: 16.33 GB
RAMUsage: 48.8%
ModulesCount: 4
Modules:
  Manufacturer: Unknown
  Capacity: 8.00 GB
  Speed: 2133 MHz
  Type: DDR4
  FormFactor: DIMM
  PartNumber: CMK8GX4M1A2400C14

===========================================================================
[ DISCOS ]
===========================================================================

PhysicalDrives:
  Name: Samsung SSD 970 EVO 1TB
  Size: 931.51 GB
  Type: SSD
  Interface: NVMe
  Status: OK

Partitions:
  Device: C:\
  Mountpoint: C:\
  FileSystem: NTFS
  Total: 930.58 GB
  Used: 519.07 GB
  Free: 411.51 GB
  PercentUsed: 55.8%

===========================================================================
[ CPU ]
===========================================================================

Name: AMD Ryzen 5 5500
NumberOfCores: 6
NumberOfLogicalProcessors: 12
MaxClockSpeed: 3600 MHz
CurrentClockSpeed: 3600 MHz
Architecture: 9
SocketDesignation: AM4
L2CacheSize: 3072 KB
L3CacheSize: 16384 KB
CPUUsage: 15.0%
```

---

## ⚙️ Características técnicas

- **Lenguaje**: Python 3.13+
- **Interfaz**: PyQt6 (GUI moderna dark theme con soporte i18n)
- **Idiomas**: Español e Inglés con módulo de traducciones centralizado
- **Fuentes de datos**: WMI, PowerShell, psutil, socket, registry
- **Formato salida**: TXT plano (abre en cualquier editor)
- **Compilación**: PyInstaller (ejecutable único)
- **Distribución**: Sin requerimientos de instalación

---

## 🚀 Ejecución

### Opción 1: .exe (recomendado)
```
Doble clic en PCSpecs.exe
```

### Opción 2: Script Python
```bash
python main.py
```

---

## 📋 Información

- **Versión**: 1.1 (con soporte multilingüe)
- **Autor**: @mikenagarian
- **Última actualización**: Febrero 2026
- **Compatible**: Windows 10/11 (requiere PowerShell 5.0+)
- **Idiomas soportados**: Español, Inglés

---

**Listo para usar. Sin instalación. Sin complicaciones.** ✅
