from benchmark import *
for sp in ['test','all']:
 d=get(sp);o=root/sp
 g=pd.read_csv(d.out/'groups.tsv',sep='\t')
 assert np.array_equal(d.sid,g.sid)
 sel=np.load(o/'full_sets.npz')['RadiusK_peak'][0]
 m=np.zeros(d.n,bool);m[sel]=True;dst=np.arange(d.n)
 with threadpool_limits(limits=3,user_api='blas'):
  for c in clusters(g.peak.values):
   b=c[m[c]]
   dst[c]=b[(d.peaks[c]@d.peaks[b].T).argmax(1)]
  dst[sel]=sel
 assert m[dst].all() and (g.peak.values[dst]==g.peak.values).all()
 sf=d.sf==d.sf[dst]
 a=pd.read_csv(o/'assignment.csv').query("mode=='within_group' and method=='RadiusK_peak'").iloc[0]
 assert sf[~m].sum()==a.correct
 pd.DataFrame(dict(sid=d.sid,cluster=g.peak,chosen=m,representative=d.sid[dst],similarity=(d.peaks*d.peaks[dst]).sum(1),sf_match=sf)).to_csv(o/'radius_peak_assignments.tsv',sep='\t',index=False)
 print(sp,'PASS',len(sel),sf[~m].sum())

