// Drives circles, eggs, eights and random ways past the finder of Game/Source/WipeoutBuggy/CropCircle.h: g++ -std=c++20 -O2 -Wall test-circle.cpp -o /tmp/test-circle && /tmp/test-circle
#include "../../../Game/Source/WipeoutBuggy/CropCircle.h"
#include <cstdio>
#include <random>
#include <functional>
int Bad=0;
void want(const char* What,int Got,int Least,int Most){if(Got<Least||Got>Most){++Bad;printf("WRONG: %s got %d, not %d to %d\n",What,Got,Least,Most);}}
int run(const char*n,std::function<std::pair<float,float>(float)> f,float len,float step=.6f,bool corn=true){FCropCircle C;FCropLoop L;int hits=0,s=0;for(float d=0;d<len;d+=step){auto p=f(d);if(C.Drive(p.first,p.second,corn,L)){++hits;s=L.Score;printf("  %s at %.0f m: score %d r %.1f mid %.1f %.1f rim %zu\n",n,d,L.Score,L.Radius,L.X,L.Y,L.Rim.size());}}if(!hits)printf("  %s: none\n",n);return s;}
int main(){using P=std::pair<float,float>;
 auto circ=[](float r,float wob,int k){return [=](float d)->P{float t=d/r;float q=r*(1+wob*std::sin(k*t));return {q*std::cos(t),q*std::sin(t)};};};
 want("r8 too small",run("r8 too small",circ(8,0,2),60),0,0);want("r15",run("r15",circ(15,0,2),110),10,10);run("r24",circ(24,0,2),170);want("r28 too big",run("r28 too big",circ(28,0,2),200),0,0);
 want("wobble 5%",run("wobble 5%",circ(15,.05,2),110),9,10);want("wobble 12%",run("wobble 12%",circ(15,.12,2),110),7,9);want("wobble 20%",run("wobble 20%",circ(15,.2,2),110),5,7);want("wobble 30%",run("wobble 30%",circ(15,.3,2),110),2,5);
 want("no corn",run("no corn",circ(15,0,2),110,.6f,false),0,0);
 auto entry=[](float d)->P{if(d<60)return {15,-60+d};float t=(d-60)/15;return {15*std::cos(t),15*std::sin(t)};};want("straight in, then round",run("straight in, then round",entry,170),9,10);
 auto spiral=[](float d)->P{float r=13+d*.05f;float t=d/15;return {r*std::cos(t),r*std::sin(t)};};run("spiral",spiral,140);
 auto eight=[](float d)->P{float t=d/20;return {30*std::sin(t),15*std::sin(2*t)};};run("eight",eight,200);
 auto back=[](float d)->P{if(d<60)return {d,0};if(d<66)return {60,d-60};return {126-d,6};};want("there and back",run("there and back",back,125),0,0);
 auto sq=[](float d)->P{float s=28;int k=int(d/s)%4;float r=std::fmod(d,s);if(k==0)return{r,0};if(k==1)return{s,r};if(k==2)return{s-r,s};return{0,s-r};};run("square",sq,125);
 auto tri=[](float d)->P{float s=40;int k=int(d/s)%3;float r=std::fmod(d,s)/s;P a[]={{0,0},{40,0},{20,34.6}};auto A=a[k],B=a[(k+1)%3];return{A.first+(B.first-A.first)*r,A.second+(B.second-A.second)*r};};want("triangle",run("triangle",tri,130),1,4);
 run("r15, 40 cm steps",circ(15,0,2),110,.45f);run("r15, 3 m steps",circ(15,0,2),110,3.f);
 std::mt19937 g(1);int hit=0;for(int i=0;i<300;++i){FCropCircle C;FCropLoop L;float x=0,y=0,a=0,k=0;std::normal_distribution<float>n(0,1);for(int j=0;j<2000;++j){k=k*.97f+n(g)*.012f;a+=k*.6f;x+=std::cos(a)*.6f;y+=std::sin(a)*.6f;if(C.Drive(x,y,true,L))++hit;}}printf("random driving: %d circles in 300 x 1.2 km\n",hit);
 printf(Bad?"%d WRONG\n":"all right\n",Bad);return Bad;}
