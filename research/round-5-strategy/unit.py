import numpy as np, engine as e
R=np.array([[.1,.01,0],[-.2,.02,0],[.3,-.01,.001],[0,.05,.001]]); pos=np.array([1,0,0,2])
w=wm=100000*(1-.0005)*1.01; wm*=(1-.0005)*(1-.002)*.8; wm*=1.3; wm*=(1-.002)*(1-.0002)*1.001
assert np.isclose(e.wealth(pos,R)[-1],wm)
F=np.array([[.6,0],[.6,0],[-.6,0],[-.1,-.1],[.01,.0],[0,.6]])
assert e.positions(F,1,6,.5,'points',1).tolist()==[0,0,1,2,1], e.positions(F,1,6,.5,'points',1)
assert e.positions(F,1,6,.0,'points',1).tolist()==[0,0,1,2,0]
F2=np.array([[.012,.01],[.016,.01],[.004,.01]]); assert e.positions(F2,1,4,.5,'relative',1).tolist()==[1,0,1]
assert e.verdict(120,100)==(.2,'valuable') and e.verdict(-50,-100)[0]==.5 and e.verdict(200,100)[1]=='target'
print('unit ok')
