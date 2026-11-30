"""소라고동 exe 만들기 - 터미널에서 python build_exe.py 만 치면 됨"""
import PyInstaller.__main__

PyInstaller.__main__.run([
    "main.py",
    "--onefile",                               # 파일 하나로
    "--noconsole",                             # 검은 창 없이
    "--name", "마법의소라고동",                  # exe 이름
    "--hidden-import", "pyttsx3.drivers.sapi5",  # 목소리 기능 포함
    "--hidden-import", "comtypes",
    "--clean",
    "--noconfirm",
])
