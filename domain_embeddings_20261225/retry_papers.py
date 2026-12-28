from get_full import *
idx=json.loads((st/'ids.json').read_text())
idx.update({'24':'PMC11270883','35':'PMC11697396'})
(st/'ids.json').write_text(json.dumps(idx))
def oa(i):return [v['pdf_url'] for v in json.loads((st/f'id{i}_1.json').read_text())['locations'] if v.get('pdf_url')]
def cr(i):return [v['URL'] for v in json.loads((st/f'id{i}_2.json').read_text())['message'].get('link',[]) if 'pdf' in v['URL']]
dicts={4:cr(4)[:1]+['https://www.biorxiv.org/content/10.64898/2026.07.09.737428v1.full.pdf']+oa(4),17:['https://seq2fun.dcmb.med.umich.edu/papers/2020_18.pdf'],21:['https://discovery.ucl.ac.uk/id/eprint/10086769/1/word2vec_final.pdf']+oa(21)[::-1],24:None,32:cr(32),34:cr(34)+oa(34),35:None,7:oa(7)}
with cf.ThreadPoolExecutor(5) as t:list(t.map(lambda k:do(k,dicts[k]),dicts))
