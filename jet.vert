#version 330
in vec3 p;
in vec3 axis;
in vec2 profile;
uniform vec2 origin;
uniform mat3 model;
uniform float scale;
uniform int kind;
out float k;
out vec2 direction;
out vec2 aspect;
out float taper;
void main(){
    vec3 a=model*vec3(p.x,-p.y,p.z);
    vec2 px=origin+scale*vec2(a.x,-a.y)*(1.+a.z*.00054);
    gl_Position=vec4(px/vec2(960.,-540.)+vec2(-1,1),0.,1.);
    vec3 vel=model*vec3(axis.x,-axis.y,axis.z);
    float l=length(vel.xy);
    vec2 orient=l>.008?vel.xy/l:vec2(1.,0.);
    direction=vec2(orient.x,-orient.y);
    float r=profile.x;
    float major=r+l;
    float minor=r*(1.-.26*min(1.,l))*(1.-profile.y*.46);
    gl_PointSize=max(2.,scale*2.*major);
    aspect=gl_PointSize*.5/scale/vec2(major,minor);
    taper=.54*min(l,1.);
    k=kind==1?1.:0.;
}
