import urllib.request,xml.etree.ElementTree as ET,json,datetime,pathlib
p=pathlib.Path('data');p.mkdir(exist_ok=True)
success=0
for geo in ['GB','US','AL']:
 try:
  req=urllib.request.Request('https://trends.google.com/trending/rss?geo='+geo,headers={'User-Agent':'TrendRadar/1.0'})
  with urllib.request.urlopen(req,timeout=30) as r: root=ET.fromstring(r.read())
  items=[{'title':i.findtext('title'),'traffic':next((x.text for x in i if x.tag.endswith('approx_traffic')),None)} for i in root.findall('.//item') if i.findtext('title')]
  (p/(geo+'.json')).write_text(json.dumps({'updated':datetime.datetime.now(datetime.timezone.utc).isoformat(),'items':items}))
  success+=1
 except Exception as e: print(geo,e)
if not success: raise SystemExit('No feeds could be refreshed')
