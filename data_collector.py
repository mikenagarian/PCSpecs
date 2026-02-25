import subprocess
import psutil
import wmi
import platform
import socket
import requests
from datetime import datetime
import json
import locale
import os

class DataCollector:
    def __init__(self):
        try:
            self.wmi = wmi.WMI()
        except:
            self.wmi = None

    def run_powershell_command(self, command):
        """Ejecuta un comando de PowerShell y retorna la salida."""
        try:
            # CREATE_NO_WINDOW oculta la ventana en .exe compilado
            creationflags = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0
            result = subprocess.run(
                ["powershell", "-Command", command],
                capture_output=True,
                timeout=5,
                creationflags=creationflags
            )
            return result.stdout.decode('cp1252', errors='ignore').strip()
        except Exception as e:
            return f"Error: {str(e)}"

    def get_motherboard(self):
        """Obtiene datos de la motherboard."""
        if not self.wmi:
            return {"Error": "WMI no disponible"}
        try:
            board = self.wmi.Win32_BaseBoard()[0]
            return {
                "Manufacturer": board.Manufacturer,
                "Product": board.Product,
                "SerialNumber": board.SerialNumber,
                "Version": board.Version if board.Version else "N/A"
            }
        except Exception as e:
            return {"Error": str(e)}

    def get_cpu(self):
        """Obtiene datos del CPU."""
        if not self.wmi:
            return {"Error": "WMI no disponible"}
        try:
            cpu = self.wmi.Win32_Processor()[0]
            return {
                "Name": cpu.Name,
                "NumberOfCores": cpu.NumberOfCores,
                "NumberOfLogicalProcessors": cpu.NumberOfLogicalProcessors,
                "MaxClockSpeed": f"{cpu.MaxClockSpeed} MHz",
                "CurrentClockSpeed": f"{psutil.cpu_freq().current:.0f} MHz" if psutil.cpu_freq() else "N/A",
                "Architecture": cpu.Architecture if cpu.Architecture else "N/A",
                "SocketDesignation": cpu.SocketDesignation if cpu.SocketDesignation else "N/A",
                "L2CacheSize": f"{cpu.L2CacheSize} KB" if cpu.L2CacheSize else "N/A",
                "L3CacheSize": f"{cpu.L3CacheSize} KB" if cpu.L3CacheSize else "N/A",
                "CPUUsage": f"{psutil.cpu_percent(interval=1)}%"
            }
        except Exception as e:
            return {"Error": str(e)}

    def get_ram(self):
        """Obtiene datos de RAM usando PowerShell para SMBIOSMemoryType confiable."""
        try:
            vm = psutil.virtual_memory()
            total_ram = vm.total / (1024**3)
            used_ram = vm.used / (1024**3)
            free_ram = vm.free / (1024**3)
            
            # Mapeo DIRECTO y SIMPLE de SMBIOSMemoryType
            memory_type_map = {
                24: "DDR3",
                26: "DDR4",
                34: "DDR5"
            }
            
            form_factor = {
                0: "Unknown", 1: "Other", 2: "SIP", 3: "DIP", 4: "ZIP", 
                5: "SOJ", 6: "Proprietary", 7: "SIMM", 8: "DIMM", 9: "TSOP", 
                10: "PGA", 11: "RIMM", 12: "SODIMM", 13: "SRIMM", 14: "SMD", 15: "SSMP"
            }
            
            # Obtener datos de RAM usando PowerShell (más confiable que WMI directo)
            ps_command = "Get-CimInstance Win32_PhysicalMemory | Select-Object SMBIOSMemoryType, Speed, Capacity, Manufacturer, FormFactor, PartNumber | ConvertTo-Json -Depth 10"
            ps_output = self.run_powershell_command(ps_command)
            
            modules = []
            
            if ps_output and not ps_output.startswith("Error"):
                try:
                    ram_data = json.loads(ps_output)
                    # Si solo hay un módulo, no es un array
                    if isinstance(ram_data, dict):
                        ram_data = [ram_data]
                    
                    for module in ram_data:
                        smbios_type = module.get('SMBIOSMemoryType')
                        ddr_type = memory_type_map.get(smbios_type, "Unknown")
                        
                        speed = module.get('Speed', 0)
                        capacity = module.get('Capacity', 0)
                        
                        form_code = module.get('FormFactor', 0)
                        form = form_factor.get(form_code, f"Form({form_code})")
                        
                        modules.append({
                            "Manufacturer": module.get('Manufacturer') or "Unknown",
                            "Capacity": f"{int(capacity) / (1024**3):.2f} GB" if capacity else "N/A",
                            "Speed": f"{speed} MHz" if speed else "N/A",
                            "Type": ddr_type,
                            "FormFactor": form,
                            "PartNumber": module.get('PartNumber') or "N/A"
                        })
                except Exception as e:
                    # Si PowerShell falla, fallback a WMI
                    if self.wmi:
                        for module in self.wmi.Win32_PhysicalMemory():
                            smbios_type = getattr(module, 'SMBIOSMemoryType', None)
                            ddr_type = memory_type_map.get(smbios_type, "Unknown")
                            
                            form = form_factor.get(module.FormFactor, f"Form({module.FormFactor})")
                            
                            modules.append({
                                "Manufacturer": module.Manufacturer if module.Manufacturer else "Unknown",
                                "Capacity": f"{int(module.Capacity) / (1024**3):.2f} GB",
                                "Speed": f"{module.Speed} MHz" if module.Speed else "N/A",
                                "Type": ddr_type,
                                "FormFactor": form,
                                "PartNumber": module.PartNumber if module.PartNumber else "N/A"
                            })
            elif self.wmi:
                # Fallback a WMI si PowerShell no funciona
                for module in self.wmi.Win32_PhysicalMemory():
                    smbios_type = getattr(module, 'SMBIOSMemoryType', None)
                    ddr_type = memory_type_map.get(smbios_type, "Unknown")
                    
                    form = form_factor.get(module.FormFactor, f"Form({module.FormFactor})")
                    
                    modules.append({
                        "Manufacturer": module.Manufacturer if module.Manufacturer else "Unknown",
                        "Capacity": f"{int(module.Capacity) / (1024**3):.2f} GB",
                        "Speed": f"{module.Speed} MHz" if module.Speed else "N/A",
                        "Type": ddr_type,
                        "FormFactor": form,
                        "PartNumber": module.PartNumber if module.PartNumber else "N/A"
                    })
            
            return {
                "TotalRAM": f"{total_ram:.2f} GB",
                "UsedRAM": f"{used_ram:.2f} GB",
                "FreeRAM": f"{free_ram:.2f} GB",
                "RAMUsage": f"{vm.percent}%",
                "ModulesCount": len(modules),
                "Modules": modules
            }
        except Exception as e:
            return {"Error": str(e)}

    def get_gpu(self):
        """Obtiene datos de tarjetas gráficas con VRAM y tipo de memoria."""
        if not self.wmi:
            return {"Error": "WMI no disponible"}
        try:
            gpus = []
            for gpu in self.wmi.Win32_VideoController():
                # Calcular VRAM
                vram_mb = 0
                if gpu.AdapterRAM:
                    vram_mb = int(gpu.AdapterRAM) / (1024**2)
                
                # Formatear VRAM
                if vram_mb > 1024:
                    vram_str = f"{vram_mb / 1024:.2f} GB"
                elif vram_mb > 0:
                    vram_str = f"{vram_mb:.0f} MB"
                else:
                    vram_str = "Shared/Integrated"
                
                # Detectar tipo de GPU
                gpu_name = gpu.Name or "Unknown"
                gpu_type = "Integrated"
                memory_type = "N/A"
                
                if any(brand in gpu_name for brand in ["NVIDIA", "GeForce", "RTX", "GTX", "Tesla"]):
                    gpu_type = "NVIDIA Discrete"
                    # Detectar GDDR versión basado en modelo
                    if any(x in gpu_name for x in ["RTX 4090", "RTX 4080", "RTX 4070", "RTX 4060"]):
                        memory_type = "GDDR6X"
                    elif any(x in gpu_name for x in ["RTX 30", "RTX 3090", "RTX 3080", "RTX 3070", "RTX 3060"]):
                        memory_type = "GDDR6"
                    elif any(x in gpu_name for x in ["GTX 1080", "GTX 1070", "GTX 1060", "GTX 1050"]):
                        memory_type = "GDDR5X" if "1080" in gpu_name else "GDDR5"
                    elif any(x in gpu_name for x in ["RTX 2080", "RTX 2070", "RTX 2060"]):
                        memory_type = "GDDR6"
                    else:
                        memory_type = "GDDR5/6"
                        
                elif any(brand in gpu_name for brand in ["AMD", "Radeon", "RX", "Ryzen"]):
                    gpu_type = "AMD Discrete"
                    memory_type = "GDDR6" if "RX 5" in gpu_name or "RX 6" in gpu_name else "GDDR5"
                    
                elif any(brand in gpu_name for brand in ["Intel", "Iris", "UHD", "HD Graphics"]):
                    gpu_type = "Intel Integrated"
                    memory_type = "Shared System RAM"
                
                gpus.append({
                    "Name": gpu_name,
                    "Type": gpu_type,
                    "VRAM": vram_str,
                    "MemoryType": memory_type,
                    "DriverVersion": gpu.DriverVersion if gpu.DriverVersion else "N/A",
                    "VideoProcessor": gpu.VideoProcessor if gpu.VideoProcessor else "N/A",
                    "Status": gpu.Status if gpu.Status else "N/A"
                })
            
            return gpus if gpus else {"Message": "No GPUs detected"}
        except Exception as e:
            return {"Error": str(e)}

    def get_disks(self):
        """Obtiene datos de discos usando PowerShell Get-PhysicalDisk sin adivinanzas."""
        try:
            disks = []
            partitions_info = []
            
            # Obtener discos usando PowerShell (valores exactos, sin adivinanzas)
            ps_command = "Get-PhysicalDisk | Select-Object FriendlyName, BusType, MediaType, Size | ConvertTo-Json -Depth 10"
            ps_output = self.run_powershell_command(ps_command)
            
            if ps_output and not ps_output.startswith("Error"):
                try:
                    disk_data = json.loads(ps_output)
                    # Si solo hay un disco, no es un array
                    if isinstance(disk_data, dict):
                        disk_data = [disk_data]
                    
                    for disk in disk_data:
                        friendly_name = disk.get('FriendlyName', 'Unknown')
                        bus_type = disk.get('BusType', 'Unknown')
                        media_type = disk.get('MediaType', 'Unknown')
                        size_bytes = disk.get('Size', 0)
                        
                        size_gb = int(size_bytes) / (1024**3) if size_bytes else 0
                        
                        disks.append({
                            "Name": friendly_name,
                            "Size": f"{size_gb:.2f} GB",
                            "Type": media_type,  # SSD o HDD directo del BIOS
                            "Interface": bus_type,  # SATA, NVMe, SCSI directo del BIOS
                            "SerialNumber": "N/A",  # Get-PhysicalDisk no incluye S/N fácilmente
                            "Status": "OK"
                        })
                except Exception as e:
                    # Si PowerShell falla, fallback a WMI
                    if self.wmi:
                        for disk_drive in self.wmi.Win32_DiskDrive():
                            disk_model = disk_drive.Model if disk_drive.Model else "Unknown"
                            size_gb = int(disk_drive.Size) / (1024**3) if disk_drive.Size else 0
                            
                            disks.append({
                                "Name": disk_model,
                                "Size": f"{size_gb:.2f} GB",
                                "Type": "Unknown",
                                "Interface": "Unknown",
                                "SerialNumber": disk_drive.SerialNumber if disk_drive.SerialNumber else "N/A",
                                "Status": disk_drive.Status if disk_drive.Status else "N/A"
                            })
            elif self.wmi:
                # Fallback a WMI si PowerShell no funciona
                for disk_drive in self.wmi.Win32_DiskDrive():
                    disk_model = disk_drive.Model if disk_drive.Model else "Unknown"
                    size_gb = int(disk_drive.Size) / (1024**3) if disk_drive.Size else 0
                    
                    disks.append({
                        "Name": disk_model,
                        "Size": f"{size_gb:.2f} GB",
                        "Type": "Unknown",
                        "Interface": "Unknown",
                        "SerialNumber": disk_drive.SerialNumber if disk_drive.SerialNumber else "N/A",
                        "Status": disk_drive.Status if disk_drive.Status else "N/A"
                    })
            
            # Agregar información de particiones/volúmenes
            for disk in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(disk.mountpoint)
                    partitions_info.append({
                        "Device": disk.device,
                        "Mountpoint": disk.mountpoint,
                        "FileSystem": disk.fstype,
                        "Total": f"{usage.total / (1024**3):.2f} GB",
                        "Used": f"{usage.used / (1024**3):.2f} GB",
                        "Free": f"{usage.free / (1024**3):.2f} GB",
                        "PercentUsed": f"{usage.percent}%"
                    })
                except:
                    pass
            
            return {
                "PhysicalDrives": disks,
                "Partitions": partitions_info
            }
        except Exception as e:
            return {"Error": str(e)}

    def get_bios(self):
        """Obtiene datos de BIOS."""
        if not self.wmi:
            return {"Error": "WMI no disponible"}
        try:
            bios = self.wmi.Win32_BIOS()[0]
            secure_boot = self.run_powershell_command("Confirm-SecureBootUEFI")
            tpm_status = self.run_powershell_command("Get-Tpm | Select-Object -ExpandProperty TpmPresent")
            
            return {
                "Manufacturer": bios.Manufacturer,
                "Name": bios.Name,
                "Version": bios.Version if bios.Version else "N/A",
                "ReleaseDate": bios.ReleaseDate.split(".")[0] if bios.ReleaseDate else "N/A",
                "SecureBoot": "Enabled" if "True" in secure_boot else "Disabled/Not Available",
                "TPM": "Present" if "True" in tpm_status else "Not Present"
            }
        except Exception as e:
            return {"Error": str(e)}

    def get_os(self):
        """Obtiene datos del SO."""
        if not self.wmi:
            return {"Error": "WMI no disponible"}
        try:
            os_info = self.wmi.Win32_OperatingSystem()[0]
            uptime_seconds = (datetime.now() - datetime.fromtimestamp(psutil.boot_time())).total_seconds()
            hours = int(uptime_seconds // 3600)
            minutes = int((uptime_seconds % 3600) // 60)
            
            tz_name = locale.getlocale()[0] or "Unknown"
            
            return {
                "Caption": os_info.Caption,
                "Version": os_info.Version,
                "BuildNumber": os_info.BuildNumber,
                "OSArchitecture": os_info.OSArchitecture,
                "BootTime": datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S"),
                "Uptime": f"{hours}h {minutes}m",
                "TimeZone": tz_name,
                "RegisteredUser": os_info.RegisteredUser if os_info.RegisteredUser else "N/A"
            }
        except Exception as e:
            return {"Error": str(e)}

    def get_license(self):
        """Obtiene detalles de licencia de Windows."""
        try:
            # Usar WMI en lugar de slmgr para evitar ventanas emergentes
            license_output = self.run_powershell_command(
                "Get-WmiObject SoftwareLicensingProduct -Filter 'PartialProductKey is not null' | "
                "Select-Object Name, LicenseStatus, LicenseStatusReason, Description | ConvertTo-Json"
            )
            
            license_data = "Unable to retrieve"
            if license_output and not license_output.startswith("Error"):
                try:
                    license_data = json.loads(license_output)
                except:
                    license_data = license_output
            
            return {"LicenseInfo": license_data}
        except Exception as e:
            return {"Error": str(e)}

    def get_network(self):
        """Obtiene configuración de red."""
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            
            try:
                public_ip = requests.get('https://api.ipify.org', timeout=5).text
            except:
                public_ip = "N/A"
            
            adapters = []
            if self.wmi:
                for adapter in self.wmi.Win32_NetworkAdapterConfiguration(IPEnabled=True):
                    adapters.append({
                        "Description": adapter.Description if adapter.Description else "N/A",
                        "IPAddress": ", ".join(adapter.IPAddress) if adapter.IPAddress else "N/A",
                        "SubnetMask": ", ".join(adapter.IPSubnet) if adapter.IPSubnet else "N/A",
                        "Gateway": ", ".join(adapter.DefaultIPGateway) if adapter.DefaultIPGateway else "N/A",
                        "MACAddress": adapter.MACAddress if adapter.MACAddress else "N/A",
                        "DNSServers": ", ".join(adapter.DNSServerSearchOrder) if adapter.DNSServerSearchOrder else "N/A"
                    })
            
            return {
                "Hostname": hostname,
                "LocalIP": local_ip,
                "PublicIP": public_ip,
                "NetworkInterfaces": adapters
            }
        except Exception as e:
            return {"Error": str(e)}

    def get_sound_devices(self):
        """Obtiene información de dispositivos de audio."""
        if not self.wmi:
            return {"Error": "WMI no disponible"}
        try:
            devices = []
            for device in self.wmi.Win32_SoundDevice():
                devices.append({
                    "Name": device.Name,
                    "Status": device.Status if device.Status else "Unknown",
                    "Manufacturer": device.Manufacturer if device.Manufacturer else "N/A"
                })
            return devices if devices else {"Info": "No audio devices found"}
        except Exception as e:
            return {"Error": str(e)}

    def get_usb_devices(self):
        """Obtiene información de dispositivos USB conectados."""
        if not self.wmi:
            return {"Error": "WMI no disponible"}
        try:
            devices = []
            for device in self.wmi.Win32_USBHub():
                devices.append({
                    "Name": device.Name,
                    "Status": device.Status if device.Status else "Unknown"
                })
            return devices if devices else {"Info": "No USB hubs found"}
        except Exception as e:
            return {"Error": str(e)}

    def get_battery(self):
        """Obtiene información de batería (si aplica)."""
        if not self.wmi:
            return {"Info": "WMI no disponible"}
        try:
            batteries = list(self.wmi.Win32_Battery())
            if not batteries:
                return {"Info": "No battery found (Desktop)"}
            
            battery_info = []
            for battery in batteries:
                battery_info.append({
                    "Name": battery.Name,
                    "Status": battery.Status if battery.Status else "Unknown",
                    "EstimatedRunTime": f"{battery.EstimatedRunTime} minutes" if battery.EstimatedRunTime else "Unknown",
                    "BatteryStatus": battery.BatteryStatus if battery.BatteryStatus else "Unknown"
                })
            return battery_info
        except Exception as e:
            return {"Info": f"No battery info available"}

    def get_drivers(self):
        """Obtiene drivers instalados de hardware importante."""
        if not self.wmi:
            return {"Error": "WMI no disponible"}
        try:
            drivers = []
            for driver in self.wmi.Win32_PnPSignedDriver():
                if any(keyword in (driver.Description or "") for keyword in ["Display", "Audio", "Network", "USB", "Chipset"]):
                    drivers.append({
                        "Description": driver.Description if driver.Description else "N/A",
                        "DriverVersion": driver.DriverVersion if driver.DriverVersion else "N/A",
                        "Manufacturer": driver.Manufacturer if driver.Manufacturer else "N/A",
                        "DriverDate": str(driver.DriverDate)[:8] if driver.DriverDate else "N/A"
                    })
            return drivers if drivers else {"Info": "No key drivers found"}
        except Exception as e:
            return {"Error": str(e)}

    def get_security(self):
        """Obtiene información de seguridad y exclusiones de Defender."""
        try:
            defender_output = self.run_powershell_command("Get-MpComputerStatus | Select-Object -Property RealTimeProtectionEnabled, AntivirusEnabled, FullScanAge | ConvertTo-Json")
            firewall_output = self.run_powershell_command("Get-NetFirewallProfile | Select-Object Name, Enabled | ConvertTo-Json")
            
            # Obtener exclusiones de Defender
            exclusions_output = self.run_powershell_command("Get-MpPreference | Select-Object ExclusionPath, ExclusionExtension, ExclusionProcess | ConvertTo-Json")
            
            defender_data = "Unable to retrieve"
            firewall_data = "Unable to retrieve"
            exclusions_data = {}
            
            if defender_output and not defender_output.startswith("Error"):
                try:
                    defender_data = json.loads(defender_output)
                except:
                    defender_data = defender_output
            
            if firewall_output and not firewall_output.startswith("Error"):
                try:
                    firewall_data = json.loads(firewall_output)
                except:
                    firewall_data = firewall_output
            
            if exclusions_output and not exclusions_output.startswith("Error"):
                try:
                    exclusions_raw = json.loads(exclusions_output)
                    exclusions_data = {
                        "ExclusionPath": exclusions_raw.get("ExclusionPath", []) if isinstance(exclusions_raw, dict) else [],
                        "ExclusionExtension": exclusions_raw.get("ExclusionExtension", []) if isinstance(exclusions_raw, dict) else [],
                        "ExclusionProcess": exclusions_raw.get("ExclusionProcess", []) if isinstance(exclusions_raw, dict) else []
                    }
                except:
                    exclusions_data = {"Info": "Unable to parse exclusions"}
            else:
                exclusions_data = {"Info": "Unable to retrieve exclusions"}
            
            return {
                "WindowsDefender": defender_data,
                "Firewall": firewall_data,
                "DefenderExclusions": exclusions_data
            }
        except Exception as e:
            return {"Error": str(e)}

    def get_installed_programs(self):
        """Obtiene lista de programas instalados (primeros 20)."""
        try:
            programs_output = self.run_powershell_command(
                "Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | "
                "Select-Object DisplayName, DisplayVersion | Where-Object {$_.DisplayName} | Select-Object -First 20 | ConvertTo-Json"
            )
            
            programs_data = "Unable to retrieve"
            if programs_output and not programs_output.startswith("Error"):
                try:
                    programs_data = json.loads(programs_output)
                except:
                    programs_data = programs_output
            
            return {"Programs": programs_data if isinstance(programs_data, list) else [{"DisplayName": programs_data}]}
        except Exception as e:
            return {"Error": str(e)}

    def get_system_info(self):
        """Obtiene información general de sistema."""
        try:
            info = {
                "ComputerName": socket.gethostname(),
                "UserName": subprocess.run(["whoami"], capture_output=True, text=True, encoding='cp1252', errors='ignore', creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0).stdout.strip(),
                "ProcessorCount": psutil.cpu_count(),
                "PhysicalCoreCount": psutil.cpu_count(logical=False),
                "StandbyMemory": f"{psutil.virtual_memory().available / (1024**3):.2f} GB"
            }
            return info
        except Exception as e:
            return {"Error": str(e)}

    def collect_all_data(self, progress_callback):
        import threading
        import time
        
        data = {}
        steps = [
            ("Obteniendo Información del Sistema", self.get_system_info),
            ("Obteniendo Motherboard", self.get_motherboard),
            ("Obteniendo CPU", self.get_cpu),
            ("Obteniendo RAM", self.get_ram),
            ("Obteniendo GPU", self.get_gpu),
            ("Obteniendo Discos", self.get_disks),
            ("Obteniendo BIOS", self.get_bios),
            ("Obteniendo SO", self.get_os),
            ("Obteniendo Red", self.get_network),
            ("Obteniendo Dispositivos de Audio", self.get_sound_devices),
            ("Obteniendo Dispositivos USB", self.get_usb_devices),
            ("Obteniendo Información de Batería", self.get_battery),
            ("Obteniendo Drivers", self.get_drivers),
            ("Obteniendo Información de Seguridad", self.get_security),
            ("Obteniendo Programas Instalados", self.get_installed_programs),
            ("Obteniendo Licencia", self.get_license)
        ]

        for label, func in steps:
            result_box = {}
            error_box = {}
            
            # Ejecutar función en background thread
            def run_func():
                try:
                    result_box['value'] = func()
                except Exception as e:
                    error_box['error'] = str(e)
            
            thread = threading.Thread(target=run_func, daemon=True)
            thread.start()
            
            # Animar progreso mientras se ejecuta (0 a 100%)
            for step in range(0, 101):
                progress_callback(label, step, 100)
                time.sleep(0.02)  # 20ms entre steps = animación suave
                if not thread.is_alive():
                    break
            
            thread.join()
            progress_callback(label, 100, 100)
            
            # Guardar resultado
            key = label.lower().replace(" ", "_").replace("de_", "").replace("y_", "")
            if 'value' in result_box:
                data[key] = result_box['value']
            elif 'error' in error_box:
                data[key] = {'Error': error_box['error']}
        
        return data
