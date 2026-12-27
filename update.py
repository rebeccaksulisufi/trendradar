import urllib.request,xml.etree.ElementTree as ET,json,datetime,pathlib,urllib.parse,email.utils,re
p=pathlib.Path('data');p.mkdir(exist_ok=True)
queries={'London':'London UK when:2d','Transport':'London TfL transport trains when:2d','Crime':'London police crime when:2d','Entertainment':'London entertainment events when:2d','Local':'London borough local news when:2d'}
items={}
exclude=' -Canada -Ontario -Middlesex -"London Free Press" -"London Ontario"'
canadian=re.compile(r'\b(ontario|canada|canadian|middlesex county|london free press|london police service|western university|fanshawe|cbc news|ctv news|global news)\b',re.I)
for category,q in queries.items():
 try:
  url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q+exclude,'hl':'en-GB','gl':'GB','ceid':'GB:en'})
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=25) as response: root=ET.fromstring(response.read())
  for i in root.findall('.//item'):
   link=i.findtext('link'); title=i.findtext('title'); source=i.findtext('source') or 'Unknown'
   if not link or not title: continue
   if canadian.search(title+' '+source): continue
   source_url=i.find('source').get('url','') if i.find('source') is not None else ''
   if re.search(r'\.ca(?:/|$)',source_url,re.I): continue
   if link in items:
    if category not in items[link]['categories']: items[link]['categories'].append(category)
    continue
   try: date=email.utils.parsedate_to_datetime(i.findtext('pubDate')).isoformat()
   except Exception: continue
   items[link]={'title':title.removesuffix(' - '+source),'url':link,'source':source,'published':date,'categories':[category]}
 except Exception as e: print(category,e)
if not items: raise SystemExit('No news returned; retaining previous snapshot')
# Coverage proxy: similar headline words across distinct publishers, not engagement.
stop=set('london the a an in on at to of for and is as with after from by new over uk says has have was are will be it this that'.split())
def words(s): return set(re.findall(r'[a-z0-9]+',s.lower()))-stop
rows=list(items.values())
tokens=[words(x['title']) for x in rows]
for j,x in enumerate(rows):
 sources={x['source']}
 for k,y in enumerate(rows):
  common=len(tokens[j]&tokens[k]); union=len(tokens[j]|tokens[k])
  if common>=3 and union and common/union>=.42: sources.add(y['source'])
 x['coverage']=len(sources)
rows.sort(key=lambda x:x['published'],reverse=True)
(p/'london.json').write_text(json.dumps({'updated':datetime.datetime.now(datetime.timezone.utc).isoformat(),'items':rows},ensure_ascii=False))
print('Collected',len(rows),'articles')
