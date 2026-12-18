import os
GTMIN=[0]*256;LTMAX=[0]*256;POP=[0]*256;HIBIT=[0]*256
for d in range(1,256):
    GTMIN[d]=0xFF^((1<<((d&-d).bit_length()))-1)
    LTMAX[d]=(1<<(d.bit_length()-1))-1
    POP[d]=d.bit_count();HIBIT[d]=1<<(d.bit_length()-1)
STRUCT={}
def struct(N):
    s=STRUCT.get(N)
    if s:return s
    units=[tuple(r*N+c for c in range(N)) for r in range(N)]+[tuple(r*N+c for r in range(N)) for c in range(N)]
    peers=[tuple([r*N+cc for cc in range(N) if cc!=c]+[rr*N+c for rr in range(N) if rr!=r])
           for r in range(N) for c in range(N)]
    cu=[(1<<r)|(1<<(N+c)) for r in range(N) for c in range(N)]
    s=(peers,units,(1<<N)-1,cu);STRUCT[N]=s;return s

def solve(N,dom,less,greater,deg):
    peers,units,FULL,CU=struct(N);M=N*N;gtmin=GTMIN;ltmax=LTMAX;pop=POP;maxdeg=max(deg)
    def propagate(dom,queue,dmask):
        inq=bytearray(M);qapp=queue.append;head=0
        for x in queue:inq[x]=1
        while head<len(queue) or dmask:
            while head<len(queue):
                x=queue[head];head+=1;inq[x]=0;dx=dom[x]
                if not dx:return False
                if dx&(dx-1)==0:
                    ndx=~dx
                    for p in peers[x]:
                        dp=dom[p];nd=dp&ndx
                        if nd!=dp:
                            if not nd:return False
                            dom[p]=nd;dmask|=CU[p]
                            if not inq[p]:inq[p]=1;qapp(p)
                for y in less[x]:
                    dy=dom[y];ny=dy&gtmin[dx];nx=dx&ltmax[dy]
                    if not nx or not ny:return False
                    if nx!=dx:
                        dom[x]=nx;dx=nx
                        dmask|=CU[x]
                        if not inq[x]:inq[x]=1;qapp(x)
                    if ny!=dy:
                        dom[y]=ny
                        dmask|=CU[y]
                        if not inq[y]:inq[y]=1;qapp(y)
                for y in greater[x]:
                    dy=dom[y];ny=dy&ltmax[dx];nx=dx&gtmin[dy]
                    if not nx or not ny:return False
                    if nx!=dx:
                        dom[x]=nx;dx=nx
                        dmask|=CU[x]
                        if not inq[x]:inq[x]=1;qapp(x)
                    if ny!=dy:
                        dom[y]=ny
                        dmask|=CU[y]
                        if not inq[y]:inq[y]=1;qapp(y)
            while dmask:
                lsb=dmask&-dmask;dmask^=lsb;u=lsb.bit_length()-1;once=0;twice=0
                for c in units[u]:
                    d=dom[c];twice|=once&d;once|=d
                if once!=FULL:return False
                hid=once&~twice
                while hid:
                    b=hid&-hid;hid^=b
                    for c in units[u]:
                        if dom[c]&b:
                            if dom[c]!=b:
                                dom[c]=b;dmask|=CU[c]
                                if not inq[c]:inq[c]=1;qapp(c)
                            break
                if head<len(queue):break
        return True
    def search(dom,queue,dmask):
        if not propagate(dom,queue,dmask):return None
        best=-1;bestc=99;bestd=-1
        for i,d in enumerate(dom):
            c=pop[d]
            if 1<c<bestc or (c==bestc and deg[i]>bestd):
                best=i;bestc=c;bestd=deg[i]
                if c==2 and bestd==maxdeg:break
        if best<0:return dom
        d=dom[best]
        while d:
            b=HIBIT[d];d^=b
            nd=dom[:];nd[best]=b
            r=search(nd,[best],0)
            if r is not None:return r
        return None
    init=[i for i in range(M) if dom[i]&(dom[i]-1)==0 or less[i]]
    return search(dom,init,0)

def main():
    inp=os.listdir('/input')[0]
    nums=list(map(int,open('/input/'+inp,'rb').read().split()));i=1
    T=nums[0];out=[]
    for _ in range(T):
        N=nums[i];K=nums[i+1];i+=2;FULL=(1<<N)-1;M=N*N
        dom=[(1<<(v-1)) if v else FULL for v in nums[i:i+M]];i+=M
        less=[[] for _ in range(M)];greater=[[] for _ in range(M)];deg=[0]*M
        for _ in range(K):
            r1,c1,r2,c2=nums[i],nums[i+1],nums[i+2],nums[i+3];i+=4
            a=r1*N+c1;b=r2*N+c2
            less[a].append(b);greater[b].append(a);deg[a]+=1;deg[b]+=1
        sol=solve(N,dom,less,greater,deg)
        vals=[d.bit_length() for d in sol]
        for r in range(N):
            out.append(' '.join(map(str,vals[r*N:(r+1)*N])))
    os.makedirs('/output',exist_ok=True)
    open('/output/'+inp[:-3]+'.out','w').write('\n'.join(out)+'\n')
main()
