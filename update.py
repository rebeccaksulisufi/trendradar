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
# Public community feeds: supplementary internet culture signals, not TikTok metrics.
social=[]
for community in ['OutOfTheLoop','memes','popculturechat','TikTokCringe','internetdrama']:
 try:
  req=urllib.request.Request('https://www.reddit.com/r/'+community+'/hot.json?limit=25',headers={'User-Agent':'TrendRadar:public-trend-reader:1.0'})
  with urllib.request.urlopen(req,timeout=15) as response: posts=json.load(response)['data']['children']
  for post in posts:
   d=post['data']
   if d.get('over_18') or d.get('stickied'): continue
   social.append({'title':d['title'],'source':'Reddit /r/'+community,'url':'https://www.reddit.com'+d['permalink'],'traffic':str(d.get('score',0))+' Reddit score','score':d.get('score',0)})
 except Exception as e: print(community,e)
if social:
 social.sort(key=lambda x:x['score'],reverse=True)
 (p/'social.json').write_text(json.dumps({'updated':datetime.datetime.now(datetime.timezone.utc).isoformat(),'items':social}))
if not success and not social: raise SystemExit('No feeds could be refreshed')

