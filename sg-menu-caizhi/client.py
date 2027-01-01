import json,urllib.request,os,concurrent.futures as cf
g=lambda u:urllib.request.urlopen(u,timeout=120).read()
R='/tmp/w/cl/'
def save(u,p):
    p=R+p
    if os.path.exists(p):return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for i in range(4):
        try: d=g(u);open(p,'wb').write(d);return
        except Exception as e: err=e
    print('fail',u,err)
v=json.loads(g('https://piston-meta.mojang.com/v1/packages/bf32ea63c2916b974ab4eaa7af9b7b5a333b6448/26.3.json'))
json.dump(v,open(R+'v.json','w'))
print(v['javaVersion'],v['mainClass'])
save(v['downloads']['client']['url'],'client.jar')
jobs=[]
for l in v['libraries']:
    ok=not l.get('rules') or any(r['action']=='allow' and r.get('os',{}).get('name','linux')=='linux' for r in l['rules'])
    if ok and 'artifact' in l.get('downloads',{}): a=l['downloads']['artifact'];jobs.append((a['url'],'lib/'+a['path']))
ix=g(v['assetIndex']['url']);os.makedirs(R+'assets/indexes',exist_ok=True);open(R+'assets/indexes/%s.json'%v['assetIndex']['id'],'wb').write(ix)
for n,o in json.loads(ix)['objects'].items():
    if n.startswith('minecraft/sounds/'):continue
    h=o['hash'];jobs.append(('https://resources.download.minecraft.net/%s/%s'%(h[:2],h),'assets/objects/%s/%s'%(h[:2],h)))
jr=json.loads(g('https://piston-meta.mojang.com/v1/products/java-runtime/2ec0cc96c44e5a76b9c8b7c39df7210883d12871/all.json'))
jm=json.loads(g(jr['linux'][v['javaVersion']['component']][0]['manifest']['url']))
ex=[]
for n,f in jm['files'].items():
    if f['type']=='file': jobs.append((f['downloads']['raw']['url'],'jre/'+n)); ex+=[n]*f['executable']
print(len(jobs))
with cf.ThreadPoolExecutor(24) as p:list(p.map(lambda a:save(*a),jobs))
for n in ex: os.chmod(R+'jre/'+n,0o755)
