import pandas as pd,sys
from pathlib import Path
p=Path('v2')/sys.argv[1]
for name in ['auto','primary']:
 x=pd.read_csv(p/(name+'_assignment.tsv'),sep='\t').sort_values('sid').reset_index(drop=True)
 y=pd.read_csv(p/(name+'_check.tsv'),sep='\t').sort_values('sid').reset_index(drop=True)
 pd.testing.assert_frame_equal(x,y)
 print(sys.argv[1],name,'identical')

