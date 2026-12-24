/**
 * AMD FidelityFX Super Resolution 1.0 for WebGL 2: EASU, which enlarges the finished picture along its edges, and RCAS, which
 * sharpens it at the size it is shown. Rewritten from ffx_fsr1.h (https://github.com/GPUOpen-Effects/FidelityFX-FSR) with single
 * texel reads in place of the gathers GLSL ES 3.00 lacks. Both work on the graded picture, 0 to 1 and already toned.
 *
 * Copyright (c) 2021 Advanced Micro Devices, Inc. All rights reserved.
 * Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files
 * (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge,
 * publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do
 * so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or
 * substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING
 * BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
 * OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
 */
/** `from` and `to`: the picture's size and the size it is drawn at. Twelve reads. */
export const EASU = /* glsl */ `uniform sampler2D t; uniform vec2 from,to;
  ivec2 top; vec3 at(ivec2 p){ return texelFetch(t,clamp(p,ivec2(0),top),0).rgb; }
  float lum(vec3 c){ return c.b*.5+(c.r*.5+c.g); }
  // one of the four texels about the point: which way the picture's edge runs there, and how much of an edge it is
  void turn(inout vec2 dir,inout float len,float w,float a,float b,float c,float d,float e){
    float dc=d-c, cb=c-b, x=d-b, l=clamp(abs(x)/max(max(abs(dc),abs(cb)),1e-5),0.,1.); dir.x+=x*w; len+=l*l*w;
    float ec=e-c, ca=c-a, y=e-a, m=clamp(abs(y)/max(max(abs(ec),abs(ca)),1e-5),0.,1.); dir.y+=y*w; len+=m*m*w; }
  // one read, weighed by a kernel turned along the edge and drawn out by it
  void tap(inout vec3 sum,inout float all,vec2 off,vec2 dir,vec2 len,float lob,float clip,vec3 c){
    vec2 v=vec2(dot(off,dir),dot(off,vec2(-dir.y,dir.x)))*len; float d=min(dot(v,v),clip), b=.4*d-1., a=lob*d-1.; b*=b; a*=a; b=1.5625*b-.5625; float w=b*a; sum+=c*w; all+=w; }
  void main(){
    top=textureSize(t,0)-1; vec2 q=(floor(gl_FragCoord.xy)+.5)*from/to-.5, fp=floor(q), p=q-fp; ivec2 o=ivec2(fp);
    vec3 b=at(o+ivec2(0,-1)), c=at(o+ivec2(1,-1)), e=at(o+ivec2(-1,0)), f=at(o), g=at(o+ivec2(1,0)), h=at(o+ivec2(2,0)), i=at(o+ivec2(-1,1)), j=at(o+ivec2(0,1)), k=at(o+ivec2(1,1)), l=at(o+ivec2(2,1)), n=at(o+ivec2(0,2)), m=at(o+ivec2(1,2));
    float bL=lum(b),cL=lum(c),eL=lum(e),fL=lum(f),gL=lum(g),hL=lum(h),iL=lum(i),jL=lum(j),kL=lum(k),lL=lum(l),nL=lum(n),mL=lum(m); vec2 dir=vec2(0.); float len=0.;
    turn(dir,len,(1.-p.x)*(1.-p.y),bL,eL,fL,gL,jL); turn(dir,len,p.x*(1.-p.y),cL,fL,gL,hL,kL); turn(dir,len,(1.-p.x)*p.y,fL,iL,jL,kL,nL); turn(dir,len,p.x*p.y,gL,jL,kL,lL,mL);
    float r=dot(dir,dir); dir=r<1./32768.?vec2(1.,0.):dir*inversesqrt(r); len*=.5; len*=len;
    float stretch=dot(dir,dir)/max(abs(dir.x),abs(dir.y)), lob=.5+(.21-.5)*len, clip=1./lob; vec2 len2=vec2(1.+(stretch-1.)*len,1.-.5*len); vec3 sum=vec3(0.); float all=0.;
    tap(sum,all,vec2(0.,-1.)-p,dir,len2,lob,clip,b); tap(sum,all,vec2(1.,-1.)-p,dir,len2,lob,clip,c); tap(sum,all,vec2(-1.,1.)-p,dir,len2,lob,clip,i); tap(sum,all,vec2(0.,1.)-p,dir,len2,lob,clip,j);
    tap(sum,all,-p,dir,len2,lob,clip,f); tap(sum,all,vec2(-1.,0.)-p,dir,len2,lob,clip,e); tap(sum,all,vec2(1.,1.)-p,dir,len2,lob,clip,k); tap(sum,all,vec2(2.,1.)-p,dir,len2,lob,clip,l);
    tap(sum,all,vec2(2.,0.)-p,dir,len2,lob,clip,h); tap(sum,all,vec2(1.,0.)-p,dir,len2,lob,clip,g); tap(sum,all,vec2(1.,2.)-p,dir,len2,lob,clip,m); tap(sum,all,vec2(0.,2.)-p,dir,len2,lob,clip,n);
    gl_FragColor=vec4(min(max(max(f,g),max(j,k)),max(min(min(f,g),min(j,k)),sum/all)),1.); }`;
/** `con`: the sharpening's strength, 1 the most; AMD's sample uses 2 to the power -0.2. Five reads. */
export const RCAS = /* glsl */ `uniform sampler2D t; uniform float con;
  void main(){ ivec2 p=ivec2(gl_FragCoord.xy), z=textureSize(t,0)-1; p=min(p,z);
    vec3 e=texelFetch(t,p,0).rgb, b=texelFetch(t,max(p-ivec2(0,1),ivec2(0)),0).rgb, d=texelFetch(t,max(p-ivec2(1,0),ivec2(0)),0).rgb, f=texelFetch(t,min(p+ivec2(1,0),z),0).rgb, h=texelFetch(t,min(p+ivec2(0,1),z),0).rgb;
    vec3 mn=min(min(b,d),min(f,h)), mx=max(max(b,d),max(f,h)), lo=min(mn,e)/max(4.*mx,vec3(1e-4)), hi=(1.-max(mx,e))/min(4.*mn-4.,vec3(-1e-4)), l=max(-lo,hi);
    float lobe=max(-.1875,min(max(l.r,max(l.g,l.b)),0.))*con; gl_FragColor=vec4((lobe*(b+d+h+f)+e)/(4.*lobe+1.),1.); }`;
