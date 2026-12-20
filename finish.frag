#version 330
uniform sampler2D frame,flow;
out vec4 frag;
float h(vec2 px){return sqrt(texture(flow,px).x+.001);}
void main(){
 vec2 uv=gl_FragCoord.xy/vec2(1920.,1080.);
 vec4 base=texture(frame,uv);
 vec2 val=texture(flow,uv).xy;
 vec2 e=vec2(1./1920.,0.),f=vec2(0.,1./1080.);
 if(val.x<.068){
    if(base.a>.9&&base.b>.45){
        float ao=clamp(.13*h(uv+f*3.)+.07*h(uv+f*6.-e*4.)+.057*h(uv+f*8.-e*9.),0.,.47);
        base.rgb*=vec3(1.)-ao*vec3(.67,1.,1.);
    }
    frag=base;return;
 }
 float r=h(uv);
 vec2 g=vec2(h(uv+e)-h(uv-e),h(uv+f)-h(uv-f));
 vec2 g2=vec2(h(uv+e*2.)-h(uv-e*2.),h(uv+f*2.)-h(uv-f*2.));
 vec3 n=normalize(vec3(-g-.53*g2,.12+.058*r));
 float lighting=max(0.,dot(n,normalize(vec3(-.47,.69,.65))));
 float glint=pow(max(0.,dot(n,normalize(vec3(-.42,.39,.87)))),40.)+.47*pow(max(0.,dot(n,normalize(vec3(.61,.56,.61)))),33.);
 vec3 c=mix(vec3(.36,.011,.002),vec3(.92,.116,.027),lighting*.88+.19*n.z);
 c+=vec3(1.,.89,.74)*glint*.84+vec3(.13,.024,.004)*pow(1.-n.z,2.);
 c+=vec3(.16,.061,.039)*pow(max(0.,dot(n,normalize(vec3(-.88,.12,.53)))),14.);
 if(val.y>.01)c=mix(vec3(.005,.32,.64),vec3(.29,1.,.94),min(1.,r*.27))+.46*glint;
 frag=mix(base,vec4(c,1.),smoothstep(.07,.32,val.x));
}
