#version 330
in float k;
in vec2 direction;
in vec2 aspect;
in float taper;
out vec2 result;
void main(){
    vec2 q=gl_PointCoord*2.-1.;
    vec2 d=vec2(dot(q,direction),dot(q,vec2(-direction.y,direction.x)))*aspect;
    d.y/=1.+taper*clamp(d.x,-1.,1.);
    float h=max(0.,1.-dot(d,d));
    result=h*h*h*vec2(1.,k);
}
