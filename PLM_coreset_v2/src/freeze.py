from guard import *
rows=pd.concat([pd.read_csv('v2/dev/guard_'+m+'.csv') for m in ['pair','seed','link','raw','tight']])
assert len(rows)==150
rows=rows.sort_values('score',ascending=False)
rows.to_csv('v2/guard_grid.csv',index=False)
print(rows[['mode','weight','gap','alpha','Fhit','W2','valMass','valDel','score']].head(8).round(5).to_string(index=False))
q=rows.iloc[0][['mode','weight','gap','alpha']].to_dict()
Path('v2/guard.json').write_text(json.dumps(q,indent=2))

