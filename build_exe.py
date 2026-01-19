import PyInstaller.__main__
import os
import sys

def build():
    # Increase recursion limit for deep dependency trees
    sys.setrecursionlimit(5000)
    
    params = [
        'main.py',
        '--name=MediaLoopConverterPro',
        '--onefile',
        '--windowed',
        '--collect-all=customtkinter',
        '--collect-all=windnd',
        '--collect-all=PIL',
        '--hidden-import=PIL._tkinter_finder',
        '--clean',
        '--noconfirm'
    ]

    print(f"Starting build with params: {params}")
    PyInstaller.__main__.run(params)

if __name__ == "__main__":
    build()
