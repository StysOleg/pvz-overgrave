import numpy as np
def C(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def hsv(a):
    r,g,b=a[...,0]/255,a[...,1]/255,a[...,2]/255; mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b); d=mx-mn+1e-9
    h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60; return h,np.where(mx>0,(mx-mn)/(mx+1e-9),0),mx
def lum(a): return a[...,0]*.3+a[...,1]*.59+a[...,2]*.11
