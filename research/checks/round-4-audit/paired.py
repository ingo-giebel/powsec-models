from base import *
import torch as T, torch.nn as nn,time
T.set_num_threads(1);T.set_num_interop_threads(1);device='mps';tensor=lambda x:T.as_tensor(x,dtype=T.float32,device=device)
class Aff(nn.Module):
 def __init__(self,l,r,last=False):
  super().__init__();self.w=nn.Parameter(T.empty(10,l,r).uniform_(-l**-.5,l**-.5)*(not last));self.b=nn.Parameter(T.zeros(10,1,r))
 def forward(self,x):return T.bmm(x.reshape(10,-1,self.w.size(1)),self.w)+self.b
class Net(nn.Module):
 def __init__(self,seq):
  super().__init__();self.drop=nn.Dropout(.3 if seq else .1);self.seq=seq;self.act=nn.SiLU();self.last=Aff(16,7,True);self.mix=Aff(28 if seq else 16,16);self.first=Aff(30 if seq else 12,16)
  if seq:self.layers=nn.ModuleList(Aff(48,16) for i in range(5))
 def forward(self,j):
  x=static[j];m=j.size(1)
  if self.seq:
   h=self.act(self.first(series[j[:,:,None]+lags])).reshape(10,m,63,16)
   for d,l in zip([1,2,4,8,16],self.layers):
    z=T.cat([h[:,:,:-2*d],h[:,:,d:-d],h[:,:,2*d:]],-1);h=h[:,:,2*d:]+self.drop(self.act(l(z))).reshape(10,m,-1,16)
   x=T.cat([x,h[:,:,0]],-1)
  else:x=self.drop(self.act(self.first(x)))
  return 3*T.tanh(self.last(self.drop(self.act(self.mix(x))))/3)
lags=T.arange(-62,1,device=device);levels=tensor([.05,.95]);hz=np.array([1,7,1,7,1,7]);start=time.time()
def loss(j,d,train):
 y=yy[j];v=bb[j];sv=v[:,:,:1].sqrt();ratio=y[:,:,:2]/(v[:,:,:2]*d[:,:,:2].exp());swing=ratio-1-ratio.log();e=y[:,:,2:3]-v[:,:,2:4]-sv*d[:,:,2:4];q=T.maximum(e*levels,e*(levels-1)).mean(-1,True);f=v[:,:,4:5]+d[:,:,4:5];event=y[:,:,3:4];mae=(y[:,:,:2].sqrt()-v[:,:,5:]*d[:,:,5:].exp()).abs()
 if train:q=q/sv;mae=mae/v[:,:,:2].sqrt();fall=nn.functional.softplus(f)-event*f
 else:fall=(f.sigmoid()-event).square()
 return T.cat([swing,q,fall,mae],-1)
def run(year,sequence,first,bad=False):
 global static,series,bb,yy
 X,H,Y,B,g,C=np.load('bad.npz' if bad else 'base.npz').values();B[:,4]=logit(B[:,4].clip(.0001,.9999));bb=tensor(B);yy=tensor(Y);T.manual_seed(20261224+year);last=at(str(year)+'-01-01');split=first+round(.85*(last-first));test=I[D.year==year];epochs=np.zeros(10,int);best=np.ones(10);out=np.zeros((10,len(test),7))
 for stage,stop in enumerate([split,last]):
  norm=lambda z:tensor((z-z[first:stop].mean(0))/z[first:stop].std(0));static=norm(X);series=norm(H);net=Net(sequence).to(device);opt=T.optim.AdamW(net.parameters(),lr=.001,weight_decay=.1 if sequence else .01)
  idx=lambda l,r:T.arange(l,r,device=device)[None,:].expand(10,-1);train=idx(first,stop-1);watch=idx(split,last-1);sm=tensor(I[:,None]+hz<stop);vm=tensor(I[split:last-1,None]+hz<last);zero=tensor(np.zeros((1,1,7)));scale=(loss(train,zero,True)*sm[train]).mean(1,True).clamp_min(.000001);vs=(loss(watch,zero,False)*vm).sum(1).clamp_min(.000001)
  for ep in range(1,1+(int(epochs.max()) if stage else 80)):
   net.train();draw=T.randint(first,stop-1,(25,10,256),device=device)
   for j in draw.unbind():
    opt.zero_grad(set_to_none=True);val=(loss(j,net(j),True)*sm[j]/scale).mean(1).sum();val.backward();opt.step()
   net.eval()
   with T.no_grad():
    if not stage:
     now=(((loss(watch,net(watch),False)*vm).sum(1)/vs).mean(1)).cpu().numpy();assert np.isfinite(now).all();sel=now<best-.0001;best[sel]=now[sel];epochs[sel]=ep
     if ep-epochs.max()>=10:break
    elif ep in epochs:out[epochs==ep]=net(idx(test[0],test[-1]+1)).cpu().numpy()[epochs==ep]
 print(year,sequence,first,bad,epochs,round(time.time()-start,1),flush=True);return epochs,out.mean(0)
for first in [st,at('2017-01-01')]:
 for seq in [False]:
  for y in yrs:
   e,f=run(y,seq,first);np.save(f'paired{1+seq}-{first}-{y}',f)
   if y==2021 and first==st:
    eb,fb=run(y,seq,first,True);print('bad test',np.array_equal(e,eb),np.max(abs(f[:181]-fb[:181])),np.max(abs(f[181:]-fb[181:])),flush=True)
