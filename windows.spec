# -*- mode: python ; coding: utf-8 -*-

import PyInstaller.config

PyInstaller.config.CONF['distpath'] = "./publish"

block_cipher = None

a = Analysis(['.\\main.py'],
             pathex=['.'],
             binaries=None,
             datas=[('.\\gui_frontend\\dist', 'dist')],
             hiddenimports=['clr', 
                          'scipy', 
                          'scipy._lib', 
                          'scipy.sparse.csgraph._validation', 
                          'scipy.sparse._csparsetools',
                          'scipy._lib.array_api_compat.numpy',
                          'scipy._lib.array_api_compat.numpy.fft',
                          'numpy',
                          'numpy.core._dtype_ctypes'],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

splash = Splash('splashscreen.png',
                binaries=a.binaries,
                datas=a.datas)

exe = EXE(pyz,
          splash,
          a.scripts,
          exclude_binaries=True,
          name='RoK Scanner',
          debug=False,
          strip=True,
          icon='.\\gui_frontend\\public\\favicon.ico',
          upx=True,
          console=False)

coll = COLLECT(exe,
               splash.binaries,
               a.binaries,
               a.zipfiles,
               a.datas,
               strip=False,
               upx=False,
               name='RoK Scanner')