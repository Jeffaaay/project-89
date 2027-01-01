#include <cmath>
#include <queue>
#include <vector>
#include <algorithm>
#include <cstdint>
using namespace std;
struct Node{
 int f,g,index,d;
 bool operator<(const Node &other)const{return f==other.f?g<other.g:f>other.f;}
};
extern "C" __declspec(dllexport)
int search_c(int w,int h,uint8_t* occ,int s,int t,int via_cost,int turn, int *path){
 const int wh=w*h,N=wh*2,tx=t%w,ty=(t/w)%h;
 vector<int> g(N,1000000000),back(N,-1);
 priority_queue<Node> q; g[s]=0; q.push({0,0,s,-1});
 int mv[]={1,1+w,w,w-1,-1,-1-w,-w,1-w};
 int cur=-1;
 auto H=[&](int v){
 int a=abs(v%w-tx),b=abs((v/w)%h-ty);
 return (10*max(a,b)+4*min(a,b))*11/10+(v/wh==t/wh?0:via_cost);
 };
 while(!q.empty()){
 Node n=q.top();q.pop();int u=n.index;
 if(u==t){cur=u;break;}
 if(n.g>g[u])continue;
 for(int j=0;j<9;++j){
 int v=j==8?(u+wh)%N:u+mv[j];
 if(occ[v] || (j==8 && occ[N+u%wh])) continue;
 int G=n.g+(j==8?via_cost:((j&1)?14:10)+(j!=n.d && n.d>=0 && n.d!=8?turn:0));
 if (G>=g[v])continue;
 g[v]=G;back[v]=u;q.push({G+H(v),G,v,j});
 }
 }
 int count=0;
 for(int p=cur;p!=-1;p=back[p])path[count++]=p;
 return count;
}
