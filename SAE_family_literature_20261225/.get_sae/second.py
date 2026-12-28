from grab import *
pmcs={6:'13631247',7:'12403088',12:'13898700',17:'13783198',27:'13637583'}
pmcnames={6:'41467_2026_Article_77333.pdf',7:'pnas.2506316122.pdf',12:'btag923.pdf',17:'bbag637.pdf',27:'btag685.pdf'}
def pmclinks(n,p):
 return [f'https://pmc-oa-opendata.s3.amazonaws.com/PMC{p}.1/PMC{p}.1.pdf',f'https://pmc.ncbi.nlm.nih.gov/articles/PMC{p}/pdf/'+pmcnames[n],f'https://europepmc.org/articles/PMC{p}?pdf=render',f'https://pmc.ncbi.nlm.nih.gov/articles/PMC{p}/pdf/']
tasks={n:pmclinks(n,p) for n,p in pmcs.items()}
tasks[34]=['https://raw.githubusercontent.com/xiaoyu12/ec_bench/main/manuscript/ec_prediction_benchmark_manuscript.pdf']
tasks[15]=re.findall(r'https://assets-eu\.researchsquare\.com/files/rs-11803377/[^"]+\.pdf',(tmp/'rs.txt').read_text())+['https://www.researchsquare.com/article/rs-11803377/latest.pdf']
if __name__=='__main__':run(tasks,'b',4)
