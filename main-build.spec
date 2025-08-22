# -*- mode: python ; coding: utf-8 -*-

import PyInstaller.config
import os

# Set output directory
PyInstaller.config.CONF['distpath'] = "./publish"

block_cipher = None

# Get the current directory
current_dir = os.path.dirname(os.path.abspath(__file__))

a = Analysis(['main.py'],
             pathex=[current_dir],
             binaries=None,
             datas=[('gui_frontend/dist', 'dist')],
             hiddenimports=[
                 'clr', 
                 'scipy', 
                 'scipy._lib', 
                 'scipy.sparse.csgraph._validation', 
                 'scipy.sparse._csparsetools',
                 'scipy._lib.array_api_compat.numpy',
                 'scipy._lib.array_api_compat.numpy.fft',
                 'numpy',
                 'numpy.core._dtype_ctypes',
                 'webview',
                 'bottle',
                 'pydantic',
                 'pandas',
                 'opencv-python',
                 'easyocr',
                 'paddleocr',
                 'paddlepaddle',
                 'PIL',
                 'matplotlib',
                 'plotly',
                 'openpyxl',
                 'xlsxwriter',
                 'pytesseract',
                 'tesserocr',
                 'adbutils',
                 'androidviewclient',
                 'customtkinter',
                 'rich',
                 'questionary',
                 'statsmodels',
                 'scikit-learn'
             ],
             excludes=[
                 'tkinter',
                 'test',
                 'unittest',
                 'distutils',
                 'setuptools',
                 'pkg_resources'
             ],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Add splash screen if it exists
if os.path.exists('splashscreen.png'):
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
              icon='gui_frontend/public/favicon.ico' if os.path.exists('gui_frontend/public/favicon.ico') else None,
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
else:
    exe = EXE(pyz,
              a.scripts,
              exclude_binaries=True,
              name='RoK Scanner',
              debug=False,
              strip=True,
              icon='gui_frontend/public/favicon.ico' if os.path.exists('gui_frontend/public/favicon.ico') else None,
              upx=True,
              console=False)
    coll = COLLECT(exe,
                   a.binaries,
                   a.zipfiles,
                   a.datas,
                   strip=False,
                   upx=False,
                   name='RoK Scanner')
