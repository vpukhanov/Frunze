// Imitation of the compact set of cladding products at 51 к4 and 56.
// All these finishes share the current Frunze colour grade and lighting.
// Metric UVs and unfiltered object normals are supplied by the envelope.
TEXTURE2D(_Panels); SAMPLER(sampler_Panels);

void CommercialSurface(inout float3 c, inout float3 n, float3 p, float2 uv,
                       uint k, float alt, float detail, out float gloss)
{
    gloss=0.;
    if(k==44) {
        float3 ink=SAMPLE_TEXTURE2D(_Panels,sampler_Panels,uv).rgb;
        c=uv.y<.5?ink*lerp(1.,c,.75):ink;
        gloss=.036;
        return;
    }
    if(k==45 || k==56)return;
    float2 st=abs(n.z)>.66?p.xy:float2(dot(p.xy,float2(-n.y,n.x)),p.z);
    float2 footprint=fwidth(st);
    float keep=1.-smoothstep(.037,.141,max(footprint.x,footprint.y));
    float2 brush=st*float2(1.71,.27);
    float streak=FNoise(brush*3.16);
    float coarse=FNoise(brush*.53);
    float grain=gray(surface(6,st*.249))-.28;
    float dust=gray(surface(4,st*.307))-.50;
    float dirt=saturate(.49*streak+.91*grain+.52*coarse-.27);
    float base=1.-smoothstep(.075,.79+.32*coarse,alt);
    float relief=0.;
    float rough=.13;
    if(k==47) {
        // Horizontal wood grain and a darkened lower lip.
        float2 boardUV=st*float2(.33,4.61);
        float wave=FNoise(boardUV*float2(2.136,.817))-.49;
        float wood=gray(surface(7,float2(boardUV.y+.109*wave,boardUV.x)))-.31;
        c*=.967+.25*wood+.081*wave+.052*coarse;
        c+=float3(.054,.022,-.018)*wave;
        relief=.0013*wave;
        rough=.24;
        gloss=.055;
    } else if(k==46 || k==55) {
        float2 period=k==46?float2(.392,.394):float2(.608,.319);
        float2 lines=JointCoverage(uv/period,.005/period,fwidth(uv)/period);
        float gap=lines.x+(1.-lines.x)*lines.y;
        c*=.94+.072*FHash(floor(uv/period))+.33*dust-.249*gap;
        relief=-.0032*gap;
        rough=.28;
        gloss=k==55?.051:.012;
    } else if(k==50) {
        // Formed shiplap, door slats and paint accumulated along folds.
        float rib=frac(st.y/.146);
        float clear=1.-smoothstep(.021,.099,footprint.y);
        float shadow=1.-smoothstep(.026,.168,rib);
        float lip=1.-smoothstep(.032,.12,abs(rib-.86));
        c*=.998+clear*(.114*lip-.32*shadow-.034*rib)+.29*grain-.18*dirt;
        relief=clear*(.0041*lip-.0039*shadow);
        gloss=.091;
    } else if(k==54) {
        float joint=(1.-smoothstep(.004,.037,abs(frac(uv.x*.512+.496)-.5)))*keep;
        c*=.992-.175*joint+.19*grain+.041*(streak-.49);
        relief=-.004*joint;
        gloss=.23;
    } else if(k==57) {
        float zinc=FNoise(st*float2(.22,1.437));
        c*=.979+.32*grain-.083*dirt+.07*zinc+.11*dust;
        c=lerp(c,float3(.501,.401,.29),smoothstep(.54,.91,dirt)*.305);
        rough=.32;
        gloss=.09;
    } else if(k==59) {
        float band=(.49-frac(st.y*18.4))*(1.-smoothstep(.011,.03,footprint.y));
        c*=1.+band*.24;
    } else {
        c*=.992+(k==49?.326:.22)*grain+.076*dust-.132*dirt;
        if(k==58){
            // Folded porcelain and enamel tiles. Slow dirt bands follow
            // joints rather than covering the primary colours uniformly.
            c*=1.-.076*streak*coarse;
            rough=.067;
        }
        gloss=k==49?.174:k==58?.083:.133;
    }
    if(k!=45 && k!=46 && k!=59)
        c=lerp(c,float3(.296,.257,.217),base*(.076+.397*dirt));
    if(detail>.001) {
        n=grainNormal(p,6,n,st*.249,rough*detail);
        n=grooves(p,n,relief*detail);
    }
}
