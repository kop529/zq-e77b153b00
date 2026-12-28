import sys,pymupdf as F
for n in('slide','form'):
    d=F.open(f'{sys.argv[1]}/{n}.pdf'); print(n,len(d))
    for i,p in enumerate(d): p.get_pixmap(dpi=100).save(f'{sys.argv[1]}/z_{n}{i+1}.png')
