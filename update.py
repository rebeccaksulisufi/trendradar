import urllib.request,xml.etree.ElementTree as ET,json,datetime,pathlib,urllib.parse,email.utils,re
p=pathlib.Path('data');p.mkdir(exist_ok=True)
queries={'London':'London UK when:2d','Transport':'London TfL transport trains when:2d','Crime':'London police crime when:2d','Entertainment':'London entertainment events when:2d','Local':'London borough local news when:2d'}
official={'Police reports':['news.met.police.uk','btp.police.uk','cityoflondon.police.uk','nationalcrimeagency.gov.uk','policeconduct.gov.uk'],'Emergency incidents':['london-fire.gov.uk'],'Court cases':['cps.gov.uk'],'Public alerts':['food.gov.uk','gov.uk/product-safety-alerts-reports-recalls'],'Transport investigations':['gov.uk/aaib-reports','gov.uk/raib-reports'],'Transport updates':['tfl.gov.uk'],'Council news':['london.gov.uk']}
for category,sites in official.items():
 for site in sites:
  queries[category+'|'+site]='site:'+site+' when:7d'
queries['UK news']='UK news when:2d'
queries['Unusual stories']='UK unusual strange rescue discovery news when:7d'
items={}
health={}
exclude=' -Canada -Ontario -Middlesex -"London Free Press" -"London Ontario"'
canadian=re.compile(r'\b(ontario|canada|canadian|middlesex county|london free press|london police service|western university|fanshawe|cbc news|ctv news|global news)\b',re.I)
for key,q in queries.items():
 category=key.split('|')[0]
 health[key]={'count':0,'status':'pending'}
 try:
  url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q+exclude,'hl':'en-GB','gl':'GB','ceid':'GB:en'})
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=25) as response: root=ET.fromstring(response.read())
  health[key]['status']='ok'
  for i in root.findall('.//item'):
   link=i.findtext('link'); title=i.findtext('title'); source=i.findtext('source') or 'Unknown'
   if not link or not title: continue
   if canadian.search(title+' '+source): continue
   source_url=i.find('source').get('url','') if i.find('source') is not None else ''
   if re.search(r'\.ca(?:/|$)',source_url,re.I): continue
   health[key]['count']+=1
   if link in items:
    if category not in items[link]['categories']: items[link]['categories'].append(category)
    if category in official: items[link]['official']=True
    if category in ['London','Transport','Crime','Entertainment','Local']: items[link]['scope']='London'
    continue
   try: date=email.utils.parsedate_to_datetime(i.findtext('pubDate')).isoformat()
   except Exception: continue
   items[link]={'title':title.removesuffix(' - '+source),'url':link,'source':source,'published':date,'categories':[category],'official':category in official,'scope':'London' if category in ['London','Transport','Crime','Entertainment','Local'] or key.endswith(('news.met.police.uk','london-fire.gov.uk','cityoflondon.police.uk','tfl.gov.uk','london.gov.uk')) else 'UK'}
 except Exception as e:
  health[key]['status']='error'
  print(key,e)
if not items: raise SystemExit('No news returned; retaining previous snapshot')
# Coverage proxy: similar headline words across distinct publishers, not engagement.
stop=set('london the a an in on at to of for and is as with after from by new over uk says has have was are will be it this that'.split())
def words(s): return set(re.findall(r'[a-z0-9]+',s.lower()))-stop
rows=list(items.values())
tokens=[words(x['title']) for x in rows]
for j,x in enumerate(rows):
 sources=set() if x.get('official') else {x['source']}
 for k,y in enumerate(rows):
  common=len(tokens[j]&tokens[k]); union=len(tokens[j]|tokens[k])
  if common>=3 and union and common/union>=.42 and not y.get('official'): sources.add(y['source'])
 x['coverage']=len(sources)
rows.sort(key=lambda x:x['published'],reverse=True)
(p/'london.json').write_text(json.dumps({'updated':datetime.datetime.now(datetime.timezone.utc).isoformat(),'items':rows,'sources':health},ensure_ascii=False))
print('Collected',len(rows),'articles')
