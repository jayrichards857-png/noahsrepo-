import numpy as np
S=np.load('stems.npy'); SR=44100; h=SR//2; D=[]
for i in range(S.shape[1]//h):
    d=[20*np.log10(np.sqrt((x[i*h:(i+1)*h]**2).mean())+1e-9) for x in S]; D.append(d)
    print(f'{i/2:5.1f} '+' '.join(f'{v:6.1f}' for v in d), '<<' if d[2]>d[0]-8 and d[0]>-35 else '  ', end='\n' if i%3==2 else ' | ')
print('\nmedian',np.round(np.median(D,0),1))
