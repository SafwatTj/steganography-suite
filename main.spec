# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('C:\\Users\\Admin\\Documents\\stego_suite_de\\png_stego', 'png_stego'), ('C:\\Users\\Admin\\Documents\\stego_suite_de\\wav_stego', 'wav_stego'), ('C:\\Users\\Admin\\Documents\\stego_suite_de\\jpeg_stego', 'jpeg_stego'), ('C:\\Users\\Admin\\Documents\\stego_suite_de\\exif_stego', 'exif_stego'), ('C:\\Users\\Admin\\Documents\\stego_suite_de\\pdf_stego', 'pdf_stego'), ('C:\\Users\\Admin\\Documents\\stego_suite_de\\video_stego', 'video_stego'), ('C:\\Users\\Admin\\Documents\\stego_suite_de\\steganalysis', 'steganalysis')],
    hiddenimports=[],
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
    name='main',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
