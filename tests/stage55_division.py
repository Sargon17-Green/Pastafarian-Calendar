"""Validación de las palabras y acarreos frente a la división euclídea de Python."""
import random
M=(1<<127)-1
U=(1<<64)-1
def palabras(n):
    v=[(n>>(30*i))%2**30 for i in range(9)]
    rb=(v[0]|v[1]<<30|v[2]<<60)&U
    ra=(v[2]>>4)|(v[3]<<26)|((v[4]&127)<<56)
    qb=((v[4]>>7)|(v[5]<<23)|(v[6]<<53))&U
    qa=(v[6]>>11)|(v[7]<<19)|(v[8]<<49)
    suma=(rb+qb)&U
    ra+=qa+(suma<rb)
    rb=suma
    pasos=0
    while ra>U>>1 or (ra==U>>1 and rb==U):
        ra-=(U>>1)+(rb<U)
        rb=(rb-U)&U
        qb=(qb+1)&U
        qa+=qb==0
        pasos+=1
    assert pasos<=2
    return qa<<64|qb,ra<<64|rb,pasos

def casos():
    for k in range(255):
        for j in [-1,0,1]:
            if 0<=(1<<k)+j<1<<254:yield (1<<k)+j
    for a in [0,1,2,U-1,U,U+1,M-2,M-1,M]:
        for b in [0,1,2,U-1,U,U+1,M-2,M-1,M]:
            yield a<<127|b
    g=random.Random(55)
    for i in range(100000):yield g.getrandbits(254)
if __name__=='__main__':
    hist=[0,0,0]
    for n in casos():
        q,r,k=palabras(n)
        assert (q,r)==divmod(n,M)
        hist[k]+=1
    assert min(hist)>0
    print(hist,sum(hist))
