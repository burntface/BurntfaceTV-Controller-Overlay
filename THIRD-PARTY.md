# Component notices

BurntfaceTV Controller Overlay V.1 is an independent overlay. No affiliation with Valve or any racing team is implied. This release uses renders derived from the supplied Steam Controller and puck design files. CAD rights remain with their owners. No Valve photographs, Steam client imagery, footage or game data ship with the application.

- HID input uses the hidapi Python package 0.16.0. See HID-LICENSE.txt for the BSD terms. Native HIDAPI source and notices are at https://github.com/libusb/hidapi and https://github.com/trezor/cython-hidapi .
- Python 3.13 is redistributed with the license in notices/Python.txt.
- The portable build dynamically loads Qt 6, PySide6 Essentials and Shiboken 6.12.1. The Qt Company and contributors retain their copyrights. The LGPL v3 and GPL v3 texts are in notices. The unmodified libraries are separate in _internal and may be replaced with compatible builds. Users may modify those libraries and reverse engineer the application to debug such changes. Sources and build instructions are available at https://code.qt.io/cgit/qt/qtbase.git/ and https://code.qt.io/cgit/pyside/pyside-setup.git/ . Use the corresponding v6.12.1 tags. See https://www.qt.io/licensing/open-source-lgpl-obligations for redistribution guidance.
- PyInstaller 6.22.3 provides the bootloader. See https://pyinstaller.org/en/stable/license.html for its distribution exception.
- Hardware layout and report fields were checked against Valve's public product reference and SDL's Steam Triton driver. https://store.steampowered.com/hardware/steamcontroller/ and https://github.com/libsdl-org/SDL/blob/main/src/joystick/hidapi/SDL_hidapi_steam_triton.c
