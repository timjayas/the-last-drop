#version 330
in vec3 p,normal;
in vec2 uv;
in float id;
uniform vec2 origin;
uniform float scale,press,focus,folding;
uniform mat3 model;
out vec3 P,N,W;
out vec2 UV;
flat out int mat;
void main(){
    vec3 a=p;vec3 n=normal;mat=int(id+.5);
    if(mat==0||mat==5){
        float g=exp(-pow(abs(a.y-103.)/31.,2.));
        float sx=1.-.083*press*g;
        a.x*=sx;
        n.y-=n.x*a.x*.166*press*g*(a.y-103.)/961.;
        n.x/=sx;
    }
    if(mat==7){
        float amount=folding*smoothstep(22.,64.,a.y);
        float k=1.-amount*(.78+.10*cos(a.y*.32));
        a.x*=k;a.z*=k;
        a.x+=amount*(2.5*sin(a.y*.127)+.87*sin(a.y*.54));
        n.y+=.41*amount*cos(a.y*.32);
    }
    P=a;N=model*n;W=model*a;
    vec2 px=origin+scale*vec2(W.x,-W.y)*(1.+W.z*.00054);
    gl_Position=vec4(px/vec2(960.,-540.)+vec2(-1,1),-(W.z-focus)/400.,1.);
    UV=uv;
}
