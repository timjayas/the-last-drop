// Free-surface particle animation. Units are millimetres and seconds.
// Equal volumes reach the outlet on the time history provided by model.py.
const fs=require('fs');
const demo=process.argv[2]==='demo';
const info=JSON.parse(fs.readFileSync(demo?'data/demo.json':'data/paired.json','utf8'));
const pitch=demo?1:+(process.env.SPACING||1.32);
const dt=.0001875*pitch,step=16,h=2.22*pitch,ground=55;
const results=[];
let state=77;
function rand(){state=(1664525*state+1013904223)>>>0;return state/4294967296;}
function simulate(m,run){
const {d,end,pressure,series}=m;
const count=Math.round(m.ml*1000/pitch**3);
const alloc=()=>new Float64Array(count);
state=550+Math.floor(run/2)*413;
const hit=alloc();hit.fill(-1);
const hitX=alloc(),hitZ=alloc();
let n=0;
const blown=new Uint8Array(count);
const x=alloc(),y=alloc(),z=alloc(),u=alloc(),v=alloc(),w=alloc(),px=alloc(),py=alloc(),pz=alloc(),dx=alloc(),dy=alloc(),dz=alloc(),den=alloc(),close=alloc();
const first=new Int32Array(1<<18),next=new Int32Array(count);
const A=new Int32Array(count*70),B=new Int32Array(A.length),W=new Float64Array(A.length);
let out=demo?new Float32Array(301*2000*3):null;if(demo)out.fill(-4096);
const hash=(i,j,k)=>((i+64)+128*(j+16)+16384*(k+64))&262143;
let rotation=rand()*6,p=0;
const ring=Math.round(Math.PI*(d/2/pitch)**2);
for(let tick=0;tick<=(demo?4800:Math.floor((end+.23)/dt));tick++){
 const t=tick*dt;
 const [ml,speed]=series[Math.min(Math.floor(t/m.dt),series.length-1)];
 let target=t>=end?count:Math.floor(ml/m.ml*count);
 while(n<target){
    if(n%ring===0)rotation+=.77;
    let f=(n%ring+.5)/ring;
    let a=n*2.3999632+rotation;
    let r=Math.sqrt(f)*(d*.5-.18*pitch);
    let c=Math.cos(a),s=Math.sin(a);
    x[n]=c*r;y[n]=.14+rand()*.34;z[n]=s*r;
    // Visual breakup heuristic for the final fraction of the flow.
    // Scale the divergent speed by sqrt(overpressure/density).
    let tail=Math.max(0,(n/count-.85)/.15);
    let jet=Math.sqrt(2*pressure/1080)*1000;
    let spread=(.011+.023*f)*speed*1000+(rand()**2)*tail*jet*Math.min(1,pressure/1800)*.58;
    // Off-axis wandering and connected spurts at the end of the jet.
    const phase=t*71+Math.floor(run/2)*1.3;
    u[n]=c*spread+10*Math.sin(phase)+6*Math.cos(t*140)+speed*28+85*tail*Math.sin(tail*8);
    w[n]=s*spread+9*Math.cos(t*55)+4*Math.sin(t*180)+speed*10;
    v[n]=Math.max(14,speed*1000*(1.08-.21*f*f+.075*Math.sin(phase*2.1))+tail*(rand()-.36)*jet*.4);
    // Entrain some final droplets in a fast escaping gas jet.
    if(tail>.35&&f>.44&&rand()<.31*(pressure/2250)**1.36){
       let az=1.4+Math.floor(13*tail)*2.39+.37*(rand()-.5);
       let kick=jet*(.39+.39*rand());
       u[n]=Math.cos(az)*kick;w[n]=Math.sin(az)*kick;
       v[n]=(.58+rand()*.46)*jet;
    }
    n++;
 }
 if(demo&&tick%step===0){
   let k=tick/step*2000*3;
   for(let i=0;i<n;i++){out[k++]=x[i];out[k++]=y[i];out[k++]=z[i];}
 }
 if(!n)continue;
 if(!demo&&t>end+.17&&hit.every(a=>a>=0))break;
 first.fill(-1);p=0;
 for(let i=0;i<n;i++){
    px[i]=x[i];py[i]=y[i];pz[i]=z[i];
    v[i]+=9810*dt;
    x[i]+=dt*u[i];y[i]+=dt*v[i];z[i]+=dt*w[i];
    let ix=Math.floor(x[i]/h),iy=Math.floor(y[i]/h),iz=Math.floor(z[i]/h);
    den[i]=close[i]=dx[i]=dy[i]=dz[i]=0;
    for(let ii=ix-1;ii<=ix+1;ii++)for(let jj=iy-1;jj<=iy+1;jj++)for(let kk=iz-1;kk<=iz+1;kk++){
      for(let j=first[hash(ii,jj,kk)];j>=0;j=next[j]){
        let xx=x[i]-x[j],yy=y[i]-y[j],zz=z[i]-z[j],r2=xx*xx+yy*yy+zz*zz;
        if(r2>=h*h||r2<1e-10)continue;
        let q=1-Math.sqrt(r2)/h;
        den[i]+=q*q;den[j]+=q*q;close[i]+=q*q*q;close[j]+=q*q*q;
        A[p]=i;B[p]=j;W[p++]=q;
      }
    }
    let cell=hash(ix,iy,iz);
    next[i]=first[cell];first[cell]=i;
 }
 if(p>A.length)throw Error('increase pair store');
 for(let k=0;k<p;k++){
    let i=A[k],j=B[k],q=W[k];
    let repulse=.25*pitch*((den[i]+den[j]-8.65)*.017*q+(close[i]+close[j])*.049*q*q)/(h*(1-q));
    let viscosity=.060*q*q*dt;
    let a=repulse*(x[i]-x[j])-viscosity*(u[i]-u[j]);
    let b=repulse*(y[i]-y[j])-viscosity*(v[i]-v[j]);
    let c=repulse*(z[i]-z[j])-viscosity*(w[i]-w[j]);
    dx[i]+=a;dy[i]+=b;dz[i]+=c;dx[j]-=a;dy[j]-=b;dz[j]-=c;
 }
 for(let i=0;i<n;i++){
    x[i]+=dx[i];y[i]+=dy[i];z[i]+=dz[i];
    if(y[i]<0)y[i]=0;
    if(y[i]>ground-.46*pitch){
       y[i]=ground-.46*pitch;
       hit[i]=Math.hypot(x[i],z[i]);hitX[i]=x[i];hitZ[i]=z[i];
    }
    let contact=y[i]>ground-.57*pitch;
    let loss=contact?.82:.9999;
    u[i]=(x[i]-px[i])/dt*loss;v[i]=(y[i]-py[i])/dt*.9998;w[i]=(z[i]-pz[i])/dt*loss;
    // Brief, attenuating gust at the plate after air reaches the outlet.
    let rx=x[i]-2.2, rz=z[i]+.85;
    let az=Math.atan2(rz,rx),rr=Math.sqrt(rx*rx+rz*rz);
    let arrival=end+.024+rr*.00073;
    if(!blown[i]&&t>=arrival&&t<arrival+dt&&y[i]>ground-7&&y[i]<ground-.83){
       blown[i]=1;
       // Spatially correlated push in lobes instead of one kick per random bead.
       let lobe=Math.pow(.5+.5*Math.sin(az*7+1.7*Math.cos(az*3)+.14*rr),3);
       let impulse=Math.sqrt(2*pressure/1080)*1000*(pressure/2230)**1.25;
       impulse*=Math.min(1,rr/7)*(.068+.46*lobe+.04*rand());
       az+=.13*Math.sin(az*5)+.05*rand();
       u[i]+=impulse*Math.cos(az);w[i]+=impulse*Math.sin(az);v[i]-=impulse*(.14+.18*rand());
    }
 }
}
// Final horizontal footprint of all particles, including the layers above the plate.
for(let i=0;i<n;i++){
    hit[i]=Math.hypot(x[i],z[i]);hitX[i]=x[i];hitZ[i]=z[i];
}
if(demo){
   fs.writeFileSync('data/flow'+(8+run)+'.bin',Buffer.from(out.buffer));
   fs.writeFileSync('data/landing'+run+'.json',JSON.stringify([Array.from(hitX),Array.from(hitZ)]));
}
const distance=Array.from(hit).sort((a,b)=>a-b);
results.push([Math.floor(run/2)+1,run%2,count,distance.filter(r=>r>25).length,y.filter(d=>d<ground-15).length,distance.at(-1),distance[Math.floor(.99*count)],distance.filter(r=>r>20).length,distance.filter(r=>r>30).length]);
}
const worker=demo?0:+process.argv[2];
const cores=demo?1:+process.argv[3];
for(let j=2*worker;j<info.length;j+=2*cores){simulate(info[j],j);simulate(info[j+1],j+1);}
fs.writeFileSync('data/landing_'+(demo?'demo':worker)+'.csv',results.map(a=>a.join(',')).join('\n')+'\n');
