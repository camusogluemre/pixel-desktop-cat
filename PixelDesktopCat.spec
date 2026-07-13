# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
project_dir = Path(SPECPATH)
assets = project_dir / 'assets'
datas = []
for png_file in assets.rglob('*.png'):
    datas.append((str(png_file), str(png_file.parent.relative_to(project_dir))))
a = Analysis(['desktop_cat.py'], pathex=[str(project_dir)], binaries=[], datas=datas, hiddenimports=[], hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name='PixelDesktopCat', debug=False, bootloader_ignore_signals=False, strip=False, upx=True, upx_exclude=[], runtime_tmpdir=None, console=False, disable_windowed_traceback=False, argv_emulation=False, target_arch=None, codesign_identity=None, entitlements_file=None, icon='cat.ico')
