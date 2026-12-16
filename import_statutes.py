import urllib.request, urllib.parse, pathlib, re, time, html
from html.parser import HTMLParser
ROOT='https://webserver.rilegislature.gov/Statutes/'
class Links(HTMLParser):
 def __init__(self): super().__init__(); self.links=[]
 def handle_starttag(self,tag,attrs):
  if tag=='a':
   href=dict(attrs).get('href')
   if href: self.links.append(href)
def local(url):
 p=urllib.parse.urlsplit(url).path[len('/Statutes/'):]
 return pathlib.Path('statutes')/(p+'index.html' if p.endswith('/') or not p else p)
queue=[ROOT]; seen=set()
while queue:
 url=queue.pop(0)
 if url in seen: continue
 seen.add(url)
 for attempt in range(4):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'OceanStateStudios statutory reference archive'}),timeout=40) as response: raw=response.read().decode('cp1252',errors='replace')
   break
  except Exception:
   if attempt==3: raise
   time.sleep(2**attempt)
 parser=Links(); parser.feed(raw)
 for href in parser.links:
  dest=urllib.parse.urljoin(url,href).split('#')[0]
  if dest.startswith(ROOT) and (dest.lower().endswith(('.htm','.html','/'))) and dest not in seen: queue.append(dest)
 p=local(url); p.parent.mkdir(parents=True,exist_ok=True)
 def rewrite(m):
  dest=urllib.parse.urljoin(url,m.group(2))
  if dest.startswith(ROOT):
   import os
   return m.group(1)+os.path.relpath(local(dest),p.parent)+m.group(3)
  return m.group(0)
 raw=re.sub(r'(href=["\x27])([^"\x27]+)(["\x27])',rewrite,raw,flags=re.I)
 p.write_text(raw,encoding='utf-8')
 time.sleep(.12)
print('Archived',len(seen),'pages')
