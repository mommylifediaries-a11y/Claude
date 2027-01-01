"""Bundle small covers into one file. Usage: python3 pack_covers.py OUT.json FOLDER id id ...   (FOLDER holds <id>.jpg, 360 px wide)"""
import sys,json,base64,os
out,folder,ids=sys.argv[1],sys.argv[2],sys.argv[3:]
json.dump({i:'data:image/jpeg;base64,'+base64.b64encode(open(f'{folder}/{i}.jpg','rb').read()).decode() for i in ids if os.path.exists(f'{folder}/{i}.jpg')},open(out,'w'))
