"""Build the unsigned, relocatable x64 release. Version 1."""
from pathlib import Path
import os,sys,shutil,subprocess
src=Path(__file__).resolve().parent
os.chdir(src)
work=Path(sys.argv[1] if len(sys.argv)>1 else 'build').resolve()
work.mkdir(parents=True,exist_ok=True)
cmd=[sys.executable,'-m','PyInstaller','--noconfirm','--onedir','--windowed','--name','BurntfaceTV Controller Overlay V.1','--icon','Controller.ico','--add-data','Controller.ico:.','--distpath',str(work/'release'),'--workpath',str(work/'cache'),'--specpath',str(src),'--exclude-module','PIL','--exclude-module','tkinter']
for name in ('chassis','switches','hinge','tilt','puck','formula'):
    cmd+=['--add-data','art/'+name+'.png:art']
subprocess.run(cmd+['overlay.py'],check=True)
folder=work/'release'/'BurntfaceTV Controller Overlay V.1'
shutil.copytree('notices',folder/'notices',dirs_exist_ok=True)
for item in ('CAD-ART.md','HID-LICENSE.txt','README.md','THIRD-PARTY.md','preview.png'):
    shutil.copy2(item,folder)

