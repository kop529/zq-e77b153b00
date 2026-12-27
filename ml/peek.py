import pandas as pd,sys
def rd(f):
    for e in ('utf-8-sig','cp874'):
        try: return pd.read_csv(f,encoding=e,dtype=str,on_bad_lines='warn'),e
        except UnicodeDecodeError: pass
if __name__=='__main__':
    pd.set_option('display.width',220)
    for i in range(6):
        d,e=rd(f'dataset_11_032/{i:03d}.csv'); d=d.dropna(axis=1,how='all').dropna(how='all')
        print('\n##',i,e,d.shape,list(d.columns)); print(d.iloc[[0,1,2,len(d)//2,-2,-1]].to_string(max_colwidth=30))
        for c in d.columns:
            if d[c].nunique()<8: print(c,d[c].value_counts(dropna=False).to_dict())
    for f in ['dataset_os_002/000.csv','11_10_red_tide_2559-2561/000.csv','1331/001.csv','_11_09_marinequalityratio/000.csv']:
        d,e=rd(f); d=d.dropna(axis=1,how='all'); print('\n##',f,e,d.shape,list(d.columns)); print(d.head(3).to_string(max_colwidth=25)); print(d.nunique().to_dict())
