import { daylightFragment } from './daylight.js'

// All positions in the shaders are world metres with Y up. Shadows and
// planar reflections use the model itself. No campus photo is projected.
export const vertex = `
varying vec3 vWorld, vNormal, vColor, vLocal, vRadial;
varying vec2 vCard, vPanel;
varying float vSeed;
void main(){
  vec4 p=vec4(position,1.);
  vec3 n=normal;
  vColor=vec3(1.);
  vLocal=position;
  vPanel=vec2(1.);
  vRadial=vec3(0.,0.,1.);
  vSeed=.72;
  #ifdef USE_COLOR
    vColor=color;
  #endif
  #ifdef USE_INSTANCING
    mat3 im=mat3(instanceMatrix);
    vec3 s=vec3(dot(im[0],im[0]),dot(im[1],im[1]),dot(im[2],im[2]));
    vPanel=sqrt(s.xy);
    n=im*(n/s);
    vRadial=mat3(modelMatrix)*im*(position*inversesqrt(s));
    p=instanceMatrix*p;
    vSeed=fract(sin(dot(instanceMatrix[3].xyz,vec3(11.19,7.8,4.71)))*2554.);
    int j=gl_VertexID%6;
    vCard=vec2(j==1||j==2||j==3 ? 1. : 0.,j==2||j==3||j==4 ? 1. : 0.);
  #else
    vCard=vec2(.5);
  #endif
  #ifdef USE_INSTANCING_COLOR
    vColor*=instanceColor;
  #endif
  vNormal=normalize(mat3(modelMatrix)*n);
  vec4 world=modelMatrix*p;
  vWorld=world.xyz;
  gl_Position=projectionMatrix*viewMatrix*world;
}
`

const common = `
uniform sampler2D sky;
uniform vec3 sun, skyline, sunlight, ambient;
uniform float evening, haze, cloudShift;
vec3 skyAt(vec3 direction) {
    vec3 r=normalize(direction);
    float h=clamp(r.y,.012,.9999);
    vec2 uv=vec2(atan(r.z,r.x)/6.2831853+cloudShift,asin(clamp(.197+h*.798,.019,.999))/3.14159265+.5);
    // atan wraps at the western meridian. An implicit mip derivative there
    // pulls a stripe from a tiny mip level across the sky and the water.
    vec3 col=textureLod(sky,uv,.42).rgb;
    vec3 clouds=col;
    vec3 clear=mix(vec3(.67,.82,.999),vec3(.196,.451,.908),pow(h,.68));
    col=mix(col,clear,.485-evening*.42);
    col=pow(max(col,vec3(.001)),vec3(2.2));
    vec3 dusk=mix(vec3(.95,.43,.24),vec3(.032,.092,.24),smoothstep(0.,.48,h));
    col=mix(col,dusk*(.46+col*.8),evening);
    float blueHour=smoothstep(.56,.96,evening);
    vec3 blue=mix(vec3(.38,.43,.54),vec3(.041,.086,.19),smoothstep(.025,.83,h));
    blue+=vec3(.21,.102,.069)*pow(max(.0,dot(normalize(sun),r)),4.)*(1.-smoothstep(.0,.51,h));
    col=mix(col,blue*(.5+clouds*.68),blueHour);
    col=mix(skyline,col,smoothstep(-.012,.192,h));
    float sunDot=max(0.,dot(r,sun));
    col+=(1.-blueHour)*sunlight*(pow(sunDot,40.)*.12+pow(sunDot,800.)*.6+smoothstep(.99987,.999995,sunDot)*1.5);
    return col;
}
vec3 displayColor(vec3 v){
    v=max(v,vec3(0.));
    // Preserve the blue sky and gently compress white plaster highlights.
    v=mix(v,vec3(.75)+.25*(1.-exp(-4.*max(vec3(0.),v-.75))),step(vec3(.75),v));
    return pow(v,vec3(1./2.2));
}
`

export const skyVertex = `
varying vec3 dir;
void main(){
  dir=position;
  vec4 pos=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);
  gl_Position=pos.xyww;
}
`
export const skyFragment = common + `
varying vec3 dir;
void main(){
  gl_FragColor=vec4(displayColor(skyAt(dir)),1.);
}
`

export const finishes = [
  'surface','glass','balustrade','stone','brick','frame','roof','solar','metal','screen',
  'meadow','paving','turf','asphalt','timber','water','bronze','lamp','bark','leaves','sprays',
  'foliage','forest','palm','lattice','mark','fabric','hvac','sandstone','slate','veneer','vision'
]

export const fragment = common + `
varying vec3 vWorld, vNormal, vColor, vLocal, vRadial;
varying vec2 vCard, vPanel;
varying float vSeed;
uniform int finish;
uniform bool library, cultural, reflection, hasMirror, hasShade, hasProbe, simple;
uniform mat4 mirrorMatrix, shadeMatrix;
uniform mat4 paneMatrices[3];
uniform vec4 panePlanes[3],paneTiles[3];
uniform int paneCount;
uniform vec4 panePlane;
uniform bool hasPane, panePass;
#if SHADING_FAMILY == 2
uniform bool studyActive, studyMarked, studySun, studyIsolate;
uniform vec3 studyRight, studyUp, studyNormal, studyCenter;
uniform vec2 studySize, dotGrid;
uniform float studyIndex;
#endif
uniform sampler2D glazing;
uniform sampler2D grass, concrete, wood, paving, road, contact, sprayMap, crownMap, mirror, shadeMap;
uniform samplerCube probe;
uniform float shadowTexel, shadowBias, shadowSlope, clockTime;
${daylightFragment}
float hash(vec2 p) {
  vec3 p3=fract(p.xyx*.1031);
  p3+=dot(p3,p3.yzx+33.33);
  return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p){
  vec2 i=floor(p), f=fract(p);
  f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float grid(vec2 coord, float width){
    vec2 dx=fwidth(coord);
    vec2 edge=abs(fract(coord-.5)-.5);
    vec2 gap=1.-smoothstep(vec2(width),width+max(dx,vec2(.001)),edge);
    gap*=1.-smoothstep(vec2(.18),vec2(.61),dx);
    return max(gap.x,gap.y);
}
// Average mortar coverage across one pixel. Widening the line itself
// made the yellow walls appear to have heavy vertical stripes at 20 m.
vec2 seamArea(vec2 p, float width) {
    return floor(p)*width+min(fract(p),vec2(width));
}
float joints(vec2 uv, float width) {
    vec2 halfPixel=max(.5*fwidth(uv),vec2(.0005));
    vec2 p=uv+width*.5;
    vec2 value=(seamArea(p+halfPixel,width)-seamArea(p-halfPixel,width))/(2.*halfPixel);
    value=mix(value,vec2(width),smoothstep(vec2(.33),vec2(.83),halfPixel));
    return clamp(max(value.x,value.y),0.,1.);
}
float linearValue(vec3 c){return dot(c,vec3(.26,.63,.11));}
float shadow(vec3 n){
    if(!hasShade)return 1.;
    vec3 q=(shadeMatrix*vec4(vWorld+n*shadowBias*.74,1.)).xyz*.5+.5;
    float fade=smoothstep(.41,.50,max(abs(q.x-.5),abs(q.y-.5)));
    if(fade>=1.||q.z<0.||q.z>1.)return 1.;
    // Compare against the depth of the receiver at the centre of each
    // light texel. A single depth across the whole filter drew vertical
    // stripes on oblique white walls and the Arts Hill entrance.
    vec2 gradient=(mat3(shadeMatrix)*n).xy*shadowSlope/max(.14,dot(n,sun));
    vec2 pixels=q.xy/shadowTexel;
    ivec2 base=ivec2(floor(pixels));
    float bias=shadowBias*.00049;
    float lit=0., total=0.;
    for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
        ivec2 pixel=base+ivec2(x,y);
        vec2 offset=vec2(pixel)+.5-pixels;
        vec2 weight=max(vec2(.0),vec2(1.5)-abs(offset));
        float a=weight.x*weight.y;
        float ref=q.z+dot(gradient,offset)*shadowTexel-bias;
        lit+=a*step(ref,texelFetch(shadeMap,pixel,0).r);
        total+=a;
    }
    return mix(lit/total,1.,fade);
}
vec3 reflectionColor(vec3 r){
    vec3 base=skyAt(r);
    if(hasProbe){
        vec3 local=max(vec3(0.),textureLod(probe,r,0.).rgb);
        return mix(base,pow(local,vec3(2.2)),1.-smoothstep(.09,.42,r.y));
    }
    vec3 hill=vec3(.089,.139,.103);
    return mix(hill,base,smoothstep(-.12,.11,r.y));
}
float waterNoise(vec2 uv){
  return noise(uv)*.52+noise(uv*1.94+10.7)*.31+noise(uv*3.61+3.02)*.17;
}
vec3 lake(vec3 V, float dist){
    vec2 uv=vWorld.xz;
    vec2 v=vec2(uv.x*1.23,uv.y*4.24);
    float t=clockTime*.029;
    vec2 ripple=vec2(waterNoise(v+t),waterNoise(v*1.03-t+7.1))-.5;
    vec3 n=normalize(vec3(ripple.x*.063,1.,ripple.y*.079));
    vec3 r=reflect(-V,n);
    vec3 reflected=reflectionColor(r);
    if(hasMirror) {
      vec4 pos=mirrorMatrix*vec4(vWorld,1.);
      vec2 st=pos.xy/pos.w*.5+.5+ripple*vec2(.00334,.00481+evening*.00482)*(.35+smoothstep(20.,64.,dist)*1.9);
      if(pos.w>0.&&all(greaterThan(st,vec2(.001)))&&all(lessThan(st,vec2(.999)))){
        reflected=pow(texture2D(mirror,st).rgb,vec3(2.2));
      }
    }
    float view=clamp(dot(n,V),0.,1.);
    // The island and LRC pictures show olive scattering underneath the
    // broken reflection. Approximate a water interface above a cloudy
    // green volume. The colour is illustrative, separate from the glass lab.
    float fresnel=.0204+.9796*pow(1.-view,5.);
    float spark=pow(max(dot(r,sun),.0),960.);
    float silt=.75*noise(uv*.064)+.25*noise(uv*.215);
    vec3 deep=mix(vec3(.083,.132,.074),vec3(.176,.193,.073),silt);
    deep*=mix(.94,1.11,noise(uv*2.41))*(1.-.82*evening)*mix(.56,1.,shadow(n));
    deep*=mix(.74,1.,smoothstep(4.,23.,dist));
    vec3 tint=mix(vec3(.96,.94,.87),vec3(.68,.79,.67),smoothstep(.12,.54,view));
    if(uv.x>342. && uv.x<356. && uv.y< -72. && uv.y> -93.){
        float courses=grid(uv*vec2(3.1,4.4),.039);
        deep=vec3(.087,.181,.132)*(.86+.21*noise(uv*3.)-.112*courses);
        tint=vec3(.7,.81,.68);
        fresnel=.14+.7*pow(1.-view,2.13);
    }
    return mix(deep,reflected*tint,clamp(fresnel+.055,.065,.976))+sunlight*spark*.91;
}
// The lake wall looks into a continuous double-height room. Project the
// viewing ray onto the far wall and a ceiling grid in metres so the glow
// stays in the room while moving past the mullions.
vec3 readingLight(vec3 V,vec3 n,float edge) {
    float u=dot(vWorld.xz-vec2(183.73,89.47),vec2(.3676,-.93005));
    float y=vWorld.y;
    float slope=dot(V.xz,vec2(.3676,-.93005))/max(.21,abs(dot(n,V)));
    float rise=V.y/max(.21,abs(dot(n,V)));
    float level=y>10.7 ? 10.7 : (y>5.14 ? 5.14 : .14);
    float height=level>10. ? 12.1 : 4.88;
    float depth=level>10. ? 11.61:7.36;
    float roof=(height+level-y)/max(.005,-rise);
    float d=max(0.,min(depth,roof));
    float x=u-slope*d;
    float h=y-rise*d-level;
    float high=step(10.,level);
    float framing=smoothstep(.015,.066,abs(fract((x+.8)/5.16)-.5));
    float band=smoothstep(.08,.65,h)*(1.-smoothstep(height-.56,height-.12,h));
    float mainHall=smoothstep(8.8,10.,u)*(1.-smoothstep(26.85,27.6,u));
    float study=high*mainHall;
    float gallery=(1.-mainHall)*step(1.4,u)*(1.-step(32.,u));
    float openSpace=mix(.67+.33*sin(x*.84),.048+study*.93+.22*gallery*band,high);
    float lightLine=1.-smoothstep(.046,.133,abs(fract((x+.26)/2.62)-.5));
    float fixtures=lightLine*step(roof,depth)*(.41+.64*framing);
    fixtures+=.44*lightLine*(1.-smoothstep(.18,.36,abs(h-height+1.18)));
    float books=(.35+.65*framing)*(.67+.33*smoothstep(.009,.144,fract(h/.48)));
    float sill=1.-smoothstep(1.,1.8,h);
    float readingDesk=.73+.27*step(.47,noise(vec2(x*3.,floor(y*8.))));
    float roomDivider=1.-.5*(1.-smoothstep(.0,.14,abs(fract((x+.71)*.112)-.5)));
    float backdrop=(.49+.24*band+.23*study)*(.68+.32*framing)*roomDivider;
    float warm=openSpace*(mix(backdrop,books*readingDesk,sill*.83)+fixtures*3.);
    return vec3(1.68,1.14,.56)*warm*(1.-.182*edge)+vec3(.008,.021,.057);
}
void main(){
    if(reflection && vWorld.y<.14)discard;
    if(panePass && dot(vec4(vWorld,1.),panePlane)<.085)discard;
    vec3 V=cameraPosition-vWorld;
    float dist=max(.01,length(V));
    V/=dist;
    vec3 n=normalize(vNormal);
    if(!gl_FrontFacing)n=-n;
    vec3 base=vColor;
    vec3 color;
    float opacity=1.;
    vec2 horizontal=vWorld.xz;
    float up=abs(n.y);
    vec2 wall=vec2(vWorld.x*n.z-vWorld.z*n.x,vWorld.y);
    vec2 tc=up>.55 ? horizontal : wall;
    #if SHADING_FAMILY == 1
    bool green=true;
    #else
    bool green=false;
    #endif
    bool canopy=green && (finish==19||finish==22);
    float leafTone=1.;
    if(canopy) {
        vec4 cluster=texture2D(crownMap,vCard);
        if(cluster.a<mix(.29,.13,smoothstep(180.,750.,dist)))discard;
        leafTone=cluster.g;
        // Light the whole crown around its branching centre. Local variation
        // follows the leaf folds and the world position, avoiding a bright
        // flat rim at the edge of every intersecting fan.
        vec3 arc=normalize(vec3(vRadial.x,vRadial.y*.81+.089,vRadial.z)+vec3(.00001));
        vec3 scatter=vec3(noise(vWorld.xy*3.1),noise(vWorld.yz*4.61),noise(vWorld.xz*3.24))-.5;
        n=normalize(arc*.84+V*.28+scatter*.69+vec3(0.,(leafTone-.48)*1.12,0.));
    }
    if(green && finish==20){
        vec4 leaves=texture2D(sprayMap,vCard);
        if(leaves.a<.235)discard;
        base*=.19+leaves.rgb*vec3(1.85,1.44,1.73);
    }
    float ndl=dot(n,sun);
    float shade=shadow(n);
    if(canopy)shade=.31+.69*shade;
    float diffuse=max(0.,ndl);
    float occlusion=1.;
    if(vWorld.y<3.1){
        vec2 region=(vec2(vWorld.x,-vWorld.z)+vec2(800.,540.))/vec2(1280.,2560.);
        float ao=texture2D(contact,region).r;
        occlusion=mix(.4+.60*ao,1.,smoothstep(.07,2.84,vWorld.y));
    }
    #if SHADING_FAMILY == 3
        color=lake(V,dist);
    #elif SHADING_FAMILY == 2
    {
        vec3 R=reflect(-V,n);
        R.y+=.008*(vSeed-.5);
        vec3 reflected=reflectionColor(R);
        // At the dining terraces the glazing turns several times.
        // Sample the matching reflected eye for each of the largest
        // visible walls and fall back to the local cube off those planes.
        vec3 offset=vWorld-studyCenter;
        vec2 uvPane=vec2(dot(offset,studyRight),dot(offset,studyUp));
        bool selected=studyActive && !reflection && !panePass && (finish==1||finish==2)
            && abs(dot(offset,studyNormal))<.002 && dot(n,studyNormal)>.9995
            && all(lessThanEqual(abs(uvPane),studySize+vec2(.0007)));
        if(hasPane && !reflection && (selected||(!studyActive&&finish==1))){
            for(int i=0;i<3;i++){
                if(i>=paneCount)break;
                vec4 plane=panePlanes[i];
                if(dot(plane.xyz,n)<.9995 || abs(dot(vec4(vWorld,1.),plane))>.255)continue;
                vec4 clip=paneMatrices[i]*vec4(vWorld,1.);
                vec2 uv=clip.xy/clip.w*.5+.5;
                if(clip.w>0. && all(greaterThan(uv,vec2(.003))) && all(lessThan(uv,vec2(.997)))){
                    if(!selected)uv+=vec2(.00064,.00042)*(vSeed-.5);
                    vec4 tile=paneTiles[i];
                    vec3 local=pow(textureLod(glazing,tile.xy+tile.zw*uv,0.).rgb,vec3(2.2));
                    reflected=mix(reflected,local,.948);
                    break;
                }
            }
        }
        float f=pow(1.-max(0.,dot(n,V)),3.);
        float edge=smoothstep(.412,.505,max(abs(vLocal.x),abs(vLocal.z)));
        float strip=smoothstep(.26,.30,vLocal.z)-smoothstep(.29,.34,vLocal.z);
        float light;
        if(finish==7) {
            color=vec3(.015,.044,.096)+reflected*.14;
            // The cells follow each panel's own long and short sides, including tilted racks.
            vec2 units=max(vec2(1.),floor(vPanel*vec2(1.82,1.82)+.5));
            vec2 cells=(vLocal.xy+.5)*units;
            color+=vec3(.088,.105,.123)*grid(cells,.009);
            color+=vec3(.014,.017,.022)*grid(3.*cells,.003);
            float rim=smoothstep(.481,.497,max(abs(vLocal.x),abs(vLocal.y)));
            color=mix(color,vec3(.37,.395,.413)*(.67+.33*shade),rim);
        } else if(finish==31){
            // Narrow classroom lights look into real recesses. Let the viewer
            // see the return walls through them without projecting blinds.
            color=mix(base*.15,reflected*vec3(.78,.91,.96),.39+.53*f);
            opacity=.235+.55*f;
        } else if(finish==16){
            color=base*(.36+reflected*1.48+.44*diffuse*shade);
            color+=sunlight*pow(max(0.,dot(R,sun)),100.)*.63;
        } else {
            // Cool transmitted light with shadows under slabs, varying blind
            // positions behind panes, and reflections from the active probe.
            vec3 mirrorLight=reflected;
            float blinds=step(.862,vSeed)*step(0.14-fract(vSeed*12.8)*.5,vLocal.z);
            vec3 inside=base*vec3(.39,.64,.65)*(.321+.58*vSeed);
            inside+=vec3(.16,.14,.106)*blinds*(.86+.14*sin(vWorld.y*51.));
            // Beyond the glass, a shallow reveal projects onto the ceiling or
            // floor as the observer moves. Its depth contracts on distant panes.
            vec2 slope=vec2(dot(V,vec3(n.z,0.,-n.x)),V.y)/max(.22,abs(dot(n,V)));
            vec2 room=vLocal.xz-slope*vec2(.41,.24);
            float recess=smoothstep(.397,.503,max(abs(room.x),abs(room.y)));
            float lintel=smoothstep(.31,.434,room.y);
            inside*=1.-.52*recess+.11*lintel;
            if(library){
                float upper=step(10.7,vWorld.y);
                float line=smoothstep(15.45,15.83,vWorld.y)-smoothstep(17.99,18.28,vWorld.y);
                inside=mix(inside*1.1+vec3(.025,.073,.067),vec3(.091,.237,.27)*(.77+.26*vSeed)*(1.-.51*line-.28*lintel),upper);
                reflected=mix(reflected,skyAt(vec3(R.x,max(.042,R.y),R.z)),upper*.181);
            }
            // Neighbouring panes of one room share the same switch.
            float wing=hash(floor(vec2((wall.x+.78)/6.41,(wall.y+.41)/3.58)));
            light=evening*step(.64,wing);
            vec3 lightColor=vec3(1.37,.941,.48)*(.53+.62*wing+.27*vSeed);
            inside=mix(inside,lightColor*(.84+.43*lintel-.35*recess),light);
            if(library&&finish==1&&n.x>.45&&evening>.28){
                inside=mix(inside,readingLight(V,n,edge),smoothstep(.28,.95,evening));
            }
            vec3 reflectTint=mix(vec3(.643,.831,.987),vec3(.97,.993,1.),f);
            // Absorbing glass cuts saturation most on the diffuse rays
            // arriving from the grass and paving below the horizon.
            float scatter=.068+.242*(1.-smoothstep(-.45,.13,R.y));
            reflected=mix(reflected,vec3(linearValue(reflected)),scatter);
            float reflectivity=library ? mix(.48+.39*f,.34+.49*f,evening) : .416+.506*f;
            color=mix(inside,reflected*reflectTint,reflectivity)*(.74+.26*shade);
            color+=sunlight*(.017+pow(max(dot(sun,R),0.),300.)*.66)*shade;
            if(finish==1)color*=(1.-.128*edge-.042*strip);
            if(library){
                // Cyan-green absorption seen from the boardwalk in daylight.
                // Keep the lower reading room darker under the white canopy.
                // This tint is for the ordinary façade only. The selected
                // study pane uses the untinted optical calculation below.
                float day=1.-smoothstep(.13,.72,evening);
                vec3 tint=mix(vec3(.57,.94,.901),vec3(.82,1.09,.995),smoothstep(9.6,11.2,vWorld.y));
                color*=(1.075+.244*shade)*mix(vec3(1.),tint,day);
            }
            if(cultural && finish==1) {
                // Reflections from the first campus teaching blocks run
                // across the gallery curtain. The upper blinds stay closed
                // in the university's evening view. Its foyer remains lit.
                vec2 fromCorner=vWorld.xz-vec2(319.97,137.60);
                float u=dot(fromCorner,vec2(-.66628,.74571));
                float d=dot(fromCorner,vec2(-.74571,-.66628));
                float afterDark=smoothstep(.31,.95,evening);
                if(u>0. && u<24.4 && abs(d-2.42)<.24 && vWorld.y>8.1){
                    float blind=smoothstep(12.22,12.84,vWorld.y)*(1.-smoothstep(17.74,18.06,vWorld.y));
                    vec3 neutral=vec3(.17,.259,.302)*(.69+.44*vSeed);
                    vec3 dayGlass=mix(neutral,reflected,.677+.311*f)*vec3(.7,.893,1.);
                    vec3 nightGlass=vec3(.005,.014,.024)+vec3(.026,.037,.047)*blind;
                    nightGlass*=.78+.22*vSeed;
                    nightGlass+=reflected*vec3(.111,.117,.161);
                    color=mix(dayGlass,nightGlass,afterDark);
                }else if(u>-.4 && u<23. && d>0. && vWorld.y<7.74) {
                    float showroom=step(.45,vWorld.y)*(1.-smoothstep(3.26,4.07,vWorld.y));
                    float shift=slope.x*1.47;
                    float lightStrip=1.-smoothstep(.04,.139,abs(fract((u+shift)/3.73)-.5));
                    float curtain=.67+.33*cos((u+shift)*4.6);
                    vec3 lit=mix(vec3(.074,.106,.141),vec3(.57,.79,.96)*(.42+curtain*.43+lightStrip),showroom);
                    color=mix(color,lit+reflected*.12,afterDark);
                }
            }
            if(finish==2)opacity=.37+.52*f;
            if(selected){
                // Power reflection for unpolarised light at a single
                // air/glass boundary, also used in study-math.js.
                float eta=studyIndex;
                float mu=clamp(dot(studyNormal,V),0.,1.);
                float ct=sqrt(1.-(1.-mu*mu)/(eta*eta));
                float rs=(mu-eta*ct)/(mu+eta*ct);
                float rp=(eta*mu-ct)/(eta*mu+ct);
                float F=.5*(rs*rs+rp*rp);
                vec3 ray=reflect(-V,studyNormal);
                float d=length(ray-sun);
                float aa=clamp(fwidth(d)*.5,.00006,.0046);
                float disc=1.-smoothstep(.004643-aa,.004643+aa,d);
                // Visible radiance is tone mapped for the display. All
                // quantitative readings use the two-leg CPU ray test.
                if(studySun)mirrorLight+=sunlight*(disc*52.*shade);
                if(finish==2){
                    opacity=F+.12*(1.-F);
                    color=(F*mirrorLight+.12*(1.-F)*base)/opacity;
                }else color=mix(inside,mirrorLight,F);
                // Inspection aid. Show the incoming scene by itself so a
                // weak reflection can be identified behind the glass tint.
                if(studyIsolate){color=mirrorLight;opacity=1.;}
                if(studyMarked){
                    // Scale in metres and prefilter below one display pixel.
                    vec2 tile=(fract(uvPane/dotGrid.x+.5)-.5)*dotGrid.x;
                    float footprint=max(length(fwidth(uvPane)),.00001);
                    float coverage=1.-smoothstep(dotGrid.y-.5*footprint,dotGrid.y+.5*footprint,length(tile));
                    float fill=3.14159265*dotGrid.y*dotGrid.y/(dotGrid.x*dotGrid.x);
                    coverage=mix(coverage,fill,smoothstep(dotGrid.y,4.*dotGrid.y,footprint));
                    float alpha=opacity+coverage*(1.-opacity);
                    color=mix(color,vec3(.91,.902,.856)*(.55+.45*shade),coverage/alpha);
                    opacity=alpha;
                }
            }
        }
    }
    #elif SHADING_FAMILY == 1
        {
            // Fine leaves catch a little light from behind. The angle to
            // the sun modifies transmission, leaving the lower sprays cool.
            float pattern=noise(vWorld.xz*1.7+vWorld.y)+noise(vWorld.zy*5.36)*.54;
            float grain=noise(vWorld.xy*12.+vWorld.yz*10.);
            float density=pattern*.61+grain*.19;
            if(canopy) {
                base*=.20+1.06*leafTone*leafTone+.32*leafTone;
                if(finish==22)base*=.77;
            }
            float topShade=clamp(.78+1.31*vRadial.y,.38,1.22);
            float illum=.15+.7*max(ndl,0.)+.19*max(-ndl,0.);
            float back=pow(max(0.,dot(-V,sun)),4.)*(.48+.52*abs(ndl));
            vec3 transmitted=vec3(1.36,1.04,.51)*back*.53;
            vec3 albedo=mix(vec3(.85,.971,1.04),vec3(1.11,1.035,.82),
                            clamp(vSeed*.51+density*.57,0.,1.));
            if(finish==20||finish==23){illum=.26+abs(ndl)*.57;topShade+=.114;}
            if(finish==21){
                // Light reaches both sides of a narrow blade or petal.
                float exposed=smoothstep(-.51,.36,vLocal.z);
                topShade=.62+.49*exposed;
                illum=.28+abs(ndl)*.55;
                albedo*=mix(vec3(.72,.81,.66),vec3(1.14,1.05,.91),exposed);
            }
            color=base*albedo*(.61+density*.62)*topShade*
                 (ambient+sunlight*(vec3(1.14,1.045,.84)*illum+transmitted)*(.25+.75*shade));
        }
    #else
        {
            if(finish==29){
                // Variegated stripes of narrow grey brick. The dark
                // courses in the arcade alternate with occasional silver
                // tiles. The same masonry is lighter on the stair cores.
                vec2 unit=tc*vec2(3.784,14.864);
                unit.x+=.5*mod(floor(unit.y),2.);
                float g=hash(floor(unit));
                float j=grid(unit,.046);
                float stripe=hash(vec2(floor(unit.x*.527),floor(unit.y)));
                float grain=.73+.42*g+.21*stripe;
                vec3 stone=vec3(.97,1.,1.062)*grain;
                float small=1.-smoothstep(.19,1.04,fwidth(unit.x));
                float silver=step(.916,stripe)*step(.31,g);
                float dark=1.-smoothstep(.061,.19,linearValue(base));
                base*=mix(vec3(1.),stone,small)*(1.-.397*j);
                base+=vec3(.074,.093,.094)*small*silver*(1.+dark*.91);
                base*=.86+.34*texture2D(concrete,tc*.52).g;
            } else if(finish==28){
                vec2 p=vWorld.xy+vWorld.zy*vec2(.89,.23);
                float grain=noise(p*27.)*.32+noise(p*67.)*.28+noise(p*8.)*.4;
                float vein=noise(p*vec2(8.,2.3)+grain*2.);
                vec3 surface=texture2D(concrete,p*.82).rgb;
                base*=mix(vec3(.51,.32,.24),vec3(1.23,1.42,1.36),smoothstep(.21,.78,vein));
                base*=.28+grain*.79+surface*.95;
            } else if(finish==10) {
                // Mix two differently oriented samples before adding
                // metre-scale mowing, dry patches and small gaps in the sod.
                vec2 g=horizontal;
                vec2 crossGrain=mat2(.613,.79,-.79,.613)*g/2.319;
                float drift=noise(g*.104);
                vec3 grassTex=mix(texture2D(grass,g/3.45).rgb,texture2D(grass,crossGrain).rgb,
                                  smoothstep(.15,.84,noise(g*.316)));
                float clover=noise(g*.85+drift*2.35);
                float grassVariation=drift*.46+noise(g*.326)*.32+clover*.22;
                base*=mix(vec3(.36,.55,.425),vec3(1.05,1.02,.81),grassVariation)*(.245+grassTex*1.48);
                float dry=.55*noise(g*.213+clover*.374)+.31*clover+.14*noise(g*3.42);
                float straw=smoothstep(.635,.855,dry)*smoothstep(.55,.96,n.y);
                base=mix(base,vec3(.258,.177,.084)*(.54+grassTex*1.22),straw*.53);
                // Broad valleys and clumps of crowns over the sampled relief.
                float hills=smoothstep(4.,47.,vWorld.y);
                if(hills>.005){
                    vec2 loc=horizontal+vec2(.79,-.46)*vWorld.y;
                    vec2 woodlot=loc*.021;
                    float group=noise(woodlot)+noise(.57*woodlot.yx)*.62;
                    vec2 ridge=loc*.13+noise(woodlot*1.8);
                    float crowns=noise(ridge)+noise(ridge*2.44)*.49;
                    float shadeVal=.47+.39*group+.41*crowns;
                    shadeVal=mix(shadeVal,1.03,smoothstep(1.,4.2,length(fwidth(ridge))));
                    float light=mix(.66,1.18,smoothstep(.3,1.61,group));
                    vec3 growth=vec3(light,1.,.94)*shadeVal;
                    base=mix(base, vColor*growth, hills*.93);
                }
            } else if(finish==11){
                float s=linearValue(texture2D(paving,tc*.234).rgb);
                base*=clamp(.38+1.97*s,.46,1.3)*(.94+.12*noise(tc*.27));
            } else if(finish==12){
                float velvet=noise(tc*5.99+noise(tc*.92)*.64);
                base*=.64+.38*velvet+.18*noise(tc*.47);
                base*=.81+.37*texture2D(grass,tc*.43).g;
            } else if(finish==13){
                float s=texture2D(road,tc*.19).g;
                base*=vec3(.77,.8,.86)*(.25+2.12*s+.17*noise(tc*.34));
            } else if(finish==30){
                vec2 grain=vec2(dot(vWorld.xz,vec2(-.72,.69)),vWorld.y);
                base*=.927+.237*texture2D(wood,grain*vec2(.19,.34)).r;
            } else if(finish==18){
                vec2 grain=vec2(vLocal.x+vLocal.y*.637,vWorld.y);
                float furrow=noise(grain*vec2(23.,2.39)+noise(grain*5.));
                float ridges=smoothstep(.126,.345,furrow);
                base*=.386+.31*ridges+.49*noise(vWorld.xz*54.+vWorld.y*6.3);
                base*=.72+.275*smoothstep(-.49,-.161,vLocal.z);
            } else if(finish==14){
                vec3 timber=texture2D(wood,tc*vec2(.19,.34)).rgb;
                // The island deck uses narrow real board joints. Reduce
                // the repeated coarse plank texture where they overlap.
                float walk=step(238.,vWorld.x)*
                    step(38.,vWorld.z)*(1.-step(107.,vWorld.z))*(1.-step(1.39,vWorld.y));
                // The red boards continue up the arch. Restrict the timber
                // override to its chord so the buildings keep their finish.
                vec2 bridge=vWorld.xz-vec2(294.97,99.67);
                vec2 axis=vec2(.6322,.7748);
                float along=dot(bridge,axis);
                float across=dot(bridge,vec2(axis.y,-axis.x));
                float deck=max(walk,step(0.,along)*step(along,33.26)*
                           step(abs(across-.78),2.68)*step(vWorld.y,2.14));
                // At a grazing angle the texture's board boundaries would
                // double the real seams, so keep only a soft grain here.
                float narrow=deck*step(.84,up);
                base*=mix(.26+timber*1.58,vec3(.995)+timber*.42,deck);
                float grain=texture2D(wood,vec2(across*.14,along*.63)).r;
                base=mix(base,vColor*(1.115+grain*.31+noise(tc*5.31)*.048),narrow);
            } else if(finish==9||finish==24){
                if(finish==9){
                    // Subpixel punched metal used to flicker in the white
                    // theatre wrap. Average a full repeat as it approaches
                    // one pixel, including at an oblique viewing angle.
                    vec2 cell=tc*vec2(16.,24.);
                    vec2 footprint=max(vec2(.001),fwidth(cell));
                    vec2 delta=abs(fract(cell)-.5)-vec2(.312,.118);
                    vec2 cut=clamp(.5-delta/footprint,0.,1.);
                    float farMesh=smoothstep(.25,.86,max(footprint.x,footprint.y));
                    float aperture=mix(cut.x*cut.y,.147,farMesh);
                    float band=mix(cos(6.283185*cell.y),0.,farMesh);
                    base*=.986-.358*aperture-.057*band;
                }else{
                    vec2 unit=tc*vec2(1.83,2.43);
                    unit.x+=.5*mod(floor(unit.y),2.);
                    base*=.38+.79*grid(unit,.067);
                }
            } else if(finish==3||finish==4||finish==5||finish==6||finish==0){
                float concreteTone=texture2D(concrete,tc/5.).g;
                base*=.78+.42*concreteTone;
                if(finish==4) {
                    // The ochre tile at T1 uses aligned vertical joints,
                    // with several thin courses per square module.
                    vec2 tiles=tc*vec2(4.962,22.26);
                    float joint=joints(tiles,.056);
                    float dark=joints(tc*vec2(4.962,2.481),.026);
                    float tileGroup=hash(floor(tc*vec2(4.962,2.481)));
                    float grain=hash(floor(tiles));
                    float distant=smoothstep(.29,1.28,length(fwidth(tiles)));
                    float tone=mix(.827+.18*tileGroup+.173*grain,1.,distant);
                    base*=tone*(1.-.305*joint)*(1.-.101*dark);
                } else if(finish==5 && up<.16 && dist<48.){
                    vec2 units=tc*vec2(9.02,18.04);
                    units.x+=.5*mod(floor(units.y),2.);
                    float fine=grid(units,.028);
                    base*=1.-.18*fine;
                } else if(finish==3||finish==6){
                    base*=1.-.114*grid(tc/vec2(1.29,.72),.003);
                    if(finish==6){
                        // Irregular mineral staining on exposed concrete and
                        // roofing felt, finer scale on the horizontal faces.
                        float runoff=noise(tc*.76+noise(tc*1.96)*.73);
                        float flecks=texture2D(concrete,(tc+runoff*.29)/3.784).r;
                        float mark=runoff*.52+flecks*.45+noise(tc*3.2)*.143;
                        float wet=1.-smoothstep(.36,.54,mark);
                        float chalk=smoothstep(.64,.77,mark);
                        base*=.75+.25*noise(tc*.47)+.137*concreteTone;
                        base*=1.-.48*wet+.42*chalk;
                    }
                }
            }
            float front=clamp(.61+.5*n.y,0.,1.);
            vec3 bounce=mix(vec3(.23,.212,.19),ambient*1.28,front);
            if(finish==5||finish==0||finish==3||finish==4||finish==29)bounce+=vec3(.055,.067,.094);
            vec3 spec=reflect(-V,n);
            float gloss=finish==8?.34:finish==13?.05:.028;
            float sunScale=1.;
            bool building=finish==5||finish==0||finish==3||finish==4||finish==6||finish==29||finish==8;
            if(building||finish==11||finish==24||finish==9){
                float skyLight=visibleSky(n);
                float day=1.-smoothstep(.0,.56,evening);
                float spread=day*(1.-.61*max(0.,n.y))*(1.-.57*max(0.,-n.y));
                vec3 reflectedLight=vec3(.583,.531,.448);
                vec3 indoor=vec3(.221,.263,.324);
                vec3 daylight=bounce+reflectedLight*spread;
                daylight=mix(indoor,daylight,.22+.78*skyLight);
                bounce=mix(bounce,daylight,day);
                sunScale=1.-day*(.317-.126*max(.0,n.y));
            }
            if(finish==30) {
                // Diffuse light reflected from the pale stage reaches the cove.
                float day=1.-smoothstep(.01,.62,evening);
                bounce=mix(bounce,vec3(.834,.751,.704),day);
                sunScale=.30;
            }
            color=base*(bounce+sunlight*diffuse*shade*sunScale);
            color+=pow(max(0.,dot(spec,sun)),47.)*sunlight*gloss*shade;
            if(cultural) {
                vec2 fromCorner=vWorld.xz-vec2(319.97,137.60);
                float d=dot(fromCorner,vec2(-.74571,-.66628));
                float u=dot(fromCorner,vec2(-.66628,.74571));
                if(u<0. && vWorld.y<15.42 && vWorld.y>8.1) {
                    float field=max(0.,sin((vWorld.y-8.63)*.88))+.44;
                    float lamps=.4+.6*pow(max(0.,cos((u+d*.11)*1.297)),1.36);
                    color+=vec3(.71,.947,1.11)*lamps*field*smoothstep(.42,.9,evening)*(.78-.74*abs(n.y));
                }
            }
            if(finish==17)color+=vec3(1.,.76,.38)*(.23+evening*1.44);
        }
    #endif
    color*=occlusion;
    float hazeScale=mix(1.,.205,smoothstep(135.,960.,cameraPosition.y));
    float highland=smoothstep(11.,52.,vWorld.y)*smoothstep(520.,1230.,dist);
    float air=mix(.792,.316,highland);
    float fog=1.-exp(-pow(max(0.,dist-23.)*haze*hazeScale*air,1.32));
    vec3 midHaze=mix(skyline*.37,skyline*vec3(.128,.292,.439),highland);
    vec3 hazeColor=mix(midHaze,skyline,smoothstep(.38,.983,fog));
    color=mix(color,hazeColor,fog);
    gl_FragColor=vec4(displayColor(color),opacity);
}
`
