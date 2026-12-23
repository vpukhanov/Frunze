#ifndef FRUNZE_DASHBOARD
#define FRUNZE_DASHBOARD
TEXTURE2D(_Dials); SAMPLER(sampler_Dials);
TEXTURE2D(_Chart); SAMPLER(sampler_Chart);
float4 _Readings;
TEXTURE2D(_Rear); SAMPLER(sampler_Rear);
float _RearOn;

float3 MirrorImage(float2 uv)
{
    float3 linearView=SAMPLE_TEXTURE2D_LOD(_Rear,sampler_Rear,uv,0.).rgb;
    return sqrt(max(0.,linearView))*float3(.883,.92,.953)+.039;
}

float3 RearDisplay(float2 uv)
{
    float3 c=MirrorImage(float2(.5+(.5-uv.x)*.615,uv.y));
    float2 fromCentre=uv-.5;
    float band=abs(abs(fromCentre.x)-(.357-.381*uv.y));
    if(uv.y<.606 && uv.y>.061 && (band<.012 ||
        (abs(frac(uv.y*5.+.49)-.5)<.067 && band<.071)))
        c=uv.y<.211?float3(1.2,.266,.152):uv.y<.373?float3(1.16,.841,.029):float3(.268,.971,.428);
    return c;
}

float3 Glyph(float2 p,float index)
{
    // p is in glyph cells about the centre. Read the lower strip of the atlas.
    float2 uv=(.5+p)*float2(.0625,.21875)+float2(index*.0625,0.);
    return SAMPLE_TEXTURE2D_LOD(_Dials,sampler_Dials,uv,0.).rgb;
}

float3 Cluster(float2 tex,float speed)
{
    float2 pixel=tex*float2(1024.,400.);
    float3 c=SAMPLE_TEXTURE2D(_Dials,sampler_Dials,float2(tex.x,.21875+.78125*tex.y)).rgb;
    float2 q=pixel-float2(tex.x<.5?214.:810.,200.);
    if(abs(q.x)<195.)
    {
        float reading=tex.x<.5?_Readings.x:saturate(speed*.005);
        float angle=(reading-.5)*4.607669;
        float2 axis=float2(sin(angle),cos(angle));
        float u=dot(q,axis);
        float len=length(q);
        float across=abs(q.x*axis.y-q.y*axis.x);
        float width=lerp(5.6,2.7,saturate(u*.006));
        float needle=1.-smoothstep(width-1.2,width+1.2,across);
        if(u>-21. && u<164.)c=lerp(c,float3(1.31,.341,.213),needle);
        if(len<18.)c=len<14.?float3(.112,.118,.12):float3(.526,.597,.63);
    }
    else
    {
        float v=floor(speed+.5);
        float2 dt=(pixel-float2(512.,245.))/float2(50.,90.);
        dt.x+=v>=100.?1.5:v>=10.?1.:.5;
        if(dt.x>=0. && dt.x<(v>=100.?3.:v>=10.?2.:1.) && abs(dt.y)<.5)
        {
            float slot=floor(dt.x);
            float scale=v>=100.?100.:v>=10.?10.:1.;
            float digit=fmod(floor(v/(scale*(slot<.5?1.:slot<1.5?.1:.01))+.0001),10.);
            c=max(c,Glyph(float2(frac(dt.x)-.5,dt.y),digit));
        }
        float2 sel=(pixel-float2(558.,92.))/float2(32.,55.);
        if(abs(sel.x)<.5 && abs(sel.y)<.5)
            c=max(c,Glyph(sel,_Readings.y<0.?11.:_Readings.y==0.?13.:10.)*float3(.43,1.,.724));
    }
    return c;
}

float3 RoadDisplay(float2 uv,float2 face)
{
    float3 paper=SAMPLE_TEXTURE2D(_Chart,sampler_Chart,uv).rgb;
    float3 c=sqrt(max(0.,paper))*.881+float3(.007,.044,.071);
    float2 aspect=float2(1.86667,1.);
    float d=length((face-_Readings.zw)*aspect);
    if(d<.069)c=d<.04?float3(1.,.506,.137):float3(1.,1.,.991);
    float2 q=(face-float2(.5,.38))*aspect;
    float arrow=max(abs(q.x)*1.83+q.y-.14,-q.y-.053-abs(q.x)*.443);
    if(arrow<.028)c=arrow<0.?float3(.079,.72,1.06):float3(.036,.157,.253);
    float2 edge=min(face,1.-face)*aspect;
    return c*smoothstep(0.,.038,min(edge.x,edge.y));
}
#endif
