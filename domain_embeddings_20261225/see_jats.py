from paper_ids import *
from lxml import html as H
from collections import Counter
r=H.fromstring((st/'find_oahtml32').read_text())
b=r.xpath('//div[@class="article-content"]')[0]
for e in [b.xpath('.//figure')[1],b.xpath('.//table')[0],b.xpath('.//table')[1],b.xpath('.//div[@id="ref-auto-B1"]')[0]]:
 print('PARENT',[(v.tag,v.get('class')) for v in list(e.iterancestors())[:4]])
 print('children',[(c.tag,c.get('class')) for c in e.getparent().getparent()])
 print('txt',' '.join(e.getparent().getparent().text_content().split())[:220])
print(Counter(str(v.get("class")) for v in b.iter() if "link" in str(v.get('class')).lower()).most_common(13))
print('AUTHORS',list(dict.fromkeys([' '.join(x.text_content().split())[:86] for x in r.xpath('//*[contains(@class,"author-name")]')]))[:16])
q=E.parse(st/'find_xml4')
print(Counter([e.tag for e in q.find('body').iter()]).most_common(42))
for el in q.findall('.//fig')+q.findall('.//table-wrap'):
 print(el.attrib, ''.join(el.itertext())[:108])
print([(' '.join(''.join(x.itertext()).split())[:80]) for x in q.findall('.//contrib')])
print('refs', E.tostring(q.find('.//ref'))[:320]);print('back',[(v.tag,v.attrib) for v in q.find('back')])
