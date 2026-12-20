from pathlib import Path
import os
src=Path(__file__).resolve().parent
os.chdir(src.parents[1])
p=src/'mix.py'
s=p.read_text(encoding='utf-8-sig')
s=s.replace("folder=Path('edit/master01')","folder=Path('work/temp/airtest')").replace("report=Path('review/master01')","report=folder")
s=s.replace("# Early reflections", (src/'alt_tone.py').read_text(encoding='utf-8-sig')+"\n# Early reflections")
s=s.replace("rasp(8.708,1.14,.151","rasp(8.708,1.14,.109").replace("208.17,.023","208.17,.009").replace("209.71,.016","209.71,.005").replace("211.82,.034","211.82,.011").replace("wav('last')*.776+.201*low","wav('last')*.659+.277*low")
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})

