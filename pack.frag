#version 330
in vec3 P,N,W;
in vec2 UV;
flat in int mat;
uniform sampler2D labeltex;
uniform int full;
uniform float cut,folding;
out vec4 frag;
#define sat(x) clamp(x,0.,1.)
float hash(vec2 p){vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float value(vec2 p){
 vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);
 return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+vec2(1,1)),b.x),b.y);}
float stripe(float x,float center,float w){x=(x-center)/w;return exp(-x*x);}
float spot(vec3 N,vec3 l,float b){return pow(max(0.,dot(N,normalize(l))),b);}
void main(){
 vec3 n=normalize(N);
 if(n.z<0.)n=-n;
 vec3 v=vec3(0,0,1);
 float ang=atan(P.x,P.z);float rim=pow(1.-abs(n.z),3.);
 float light=sat(dot(n,normalize(vec3(-.68,.88,.71))));
 float glare=1.1*spot(n,vec3(-.52,.32,.78),54.)+.40*spot(n,vec3(.61,.65,.68),22.);
 float softbox=stripe(n.x,-.64,.078)*stripe(n.y,.11,.42)+.54*stripe(n.x,.80,.062)*stripe(n.y,.04,.57)+.42*stripe(n.x,-.47,.026)*stripe(n.y,.02,.38);
 vec3 c;
 if(mat==5&&P.x<cut&&P.z>0.)discard;
 if(mat==5&&P.z<0.&&P.x<cut){
   c=vec3(.035,.12,.17)+vec3(.06,.14,.16)*light+.055*rim;
   c+=vec3(.03,.1,.1)*stripe(fract(P.y*.11),.5,.043);
 }else if(mat==7){
   float seam=stripe(abs(n.x),.97,.072);
   float crease=.15*sin(P.y*.438+P.x*.15)+.12*sin(P.x*.98-P.y*.21);
   c=mix(vec3(.025,.29,.34),vec3(.43,1.,.87),sat(.5*light+.25*n.z+crease*folding));
   float meniscus=142.-pow(folding,.76)*104.+1.1*sin(P.x*.22);
   c=mix(c,vec3(1.,.095,.021)*(.70+.32*light+.20*crease),.94*(1.-smoothstep(meniscus,meniscus+1.3,P.y)));
   c+=vec3(.22,.24,.25)*(glare+softbox+seam);
 }else if(mat==6){
   c=mix(vec3(.005,.15,.19),vec3(.13,.82,.69),.71*light+.21*n.z)+.18*glare+.19*softbox+.1*rim;
 }else if(mat==0||mat==5){
   vec2 b=vec2(ang*21.,P.y*.62);
   float streak=value(b*vec2(.83,.12))*.48+.28*value(b*.27)+.24*value(b*vec2(2.1,.31));
   float marks=smoothstep(.41,.53,streak+.08*sin(P.y*.16)+.05*value(b*2.1));
   if(full==1)marks=1.;
   vec3 plastic=mix(vec3(.105,.18,.233),vec3(.61,.75,.82),(.36+.25*light+.24*rim+.11*sin(P.y*.41)));
   plastic+=.18*stripe(abs(n.x),.79,.14);
   vec3 tomato=mix(vec3(.36,.007,.002),vec3(.99,.114,.025),sat(light*.66+.32*n.z+.11));
   tomato+=vec3(.083,.016,.002)*(streak-.46);
   c=mix(plastic,tomato,.63+.37*marks);
   c=mix(c,tomato,.54*stripe(P.y,103.,52.));
   if(mat==5)c=tomato*(.91+.09*light)+vec3(.105,.006,.005);
   c*=.77+.23*smoothstep(18.,29.,P.y);
   vec4 paint=texture(labeltex,UV);
   c=mix(c,paint.rgb*vec3(.99,1.,.99)*(.72+.33*light+.095*n.z),paint.a);
   c+=vec3(.91,.97,1.)*(.34*glare+.38*softbox+.30*rim)*mix(1.,.33,paint.a);
   c+=vec3(.12,.16,.18)*stripe(n.x,.93,.05);
   c+=.012*(hash(gl_FragCoord.xy)-.5);
   if(mat==5)c+=vec3(.48,1.,.9)*stripe(P.x,cut+.33,.48);
 }else if(mat==1||mat==2){
    float grooves=mat==1&&P.y>7.75&&P.y<17.9?.048*sin(ang*104.)+.021*cos(ang*208.):0.;
    c=mix(vec3(.47,.57,.665),vec3(.98,.98,.963),.38*n.z+.76*light+.06);
    c+=vec3(.15,.16,.19)*rim+.11*softbox+.24*glare+grooves;
    if(mat==1)c*=1.-.26*stripe(P.y,7.29,.28)-.16*stripe(P.y,18.6,.61);
    if(mat==2&&P.y<6.)c*=1.-.20*stripe(P.y,5.25,.945);
 }else if(mat==3){
    float r=length(P.xz);
    c=mix(vec3(.33,.45,.57),vec3(.924,.947,.971),.8*light+.4*n.z+.22);
    c+=.1*glare+.104*stripe(r,72.,2.)-.08*stripe(r,61.,6.);
    c*=1.-.2*exp(-r*r/750.);
    if(r>68.&&r<68.86)c*=vec3(.54,.71,.77);
 }else c=vec3(.21,.014,.009);
 frag=vec4(c,1.);
}
