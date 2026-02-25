# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_all

# Recolectar completamente psutil y wmi
datas_psutil, binaries_psutil, hidden_psutil = collect_all('psutil')
datas_wmi, binaries_wmi, hidden_wmi = collect_all('wmi')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries_psutil + binaries_wmi,
    datas=datas_psutil + datas_wmi,
    hiddenimports=hidden_psutil + hidden_wmi + [
        'win32com',
        'win32com.client',
        'pythoncom',
        'pywintypes',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='PCSpecs',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,                # Sin consola
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='logo.ico',              # Icono correcto (NO lista)
    uac_admin=True,               # Siempre pedir admin
)

