"""Build the unsigned, relocatable x64 release. The default build is generic."""
from pathlib import Path
import os,sys,shutil,subprocess
src=Path(__file__).resolve().parent
os.chdir(src)
work=Path(sys.argv[1] if len(sys.argv)>1 else 'build').resolve()
work.mkdir(parents=True,exist_ok=True)
cmd=[sys.executable,'-m','PyInstaller','--noconfirm','--onedir','--windowed','--name','ApexPad','--icon','ApexPad.ico','--add-data','ApexPad.ico:.','--distpath',str(work/'release'),'--workpath',str(work/'cache'),'--specpath',str(src),'--exclude-module','PIL','--exclude-module','tkinter']
for name in ('chassis','switches','hinge','tilt','formula'):
    cmd+=['--add-data','art/'+name+'.png:art']
subprocess.run(cmd+['overlay.py'],check=True)
folder=work/'release'/'ApexPad'
shutil.copytree('notices',folder/'notices',dirs_exist_ok=True)
for item in ('HID-LICENSE.txt','README.md','THIRD-PARTY.md','preview.png'):
    shutil.copy2(item,folder)
