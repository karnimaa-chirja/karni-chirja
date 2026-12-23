#include <stdlib.h>
#include <string.h>
#include <float.h>
// S states; em index e[s]; bound[s]=1 star/boundary; next boundary nb[s] (-1); can2[s]: may jump from s-2
int al(int N,int C,int S,const float*E,const int*e,const int*bnd,const int*nb,const int*pb,const int*can2,float star,float skip,int*path){
 float*a=malloc(S*4),*b=malloc(S*4);unsigned char*B=malloc((size_t)N*S);
 for(int s=0;s<S;s++)a[s]=-1e30;a[0]=0;
 for(int t=0;t<N;t++){const float*p=E+(size_t)t*C;unsigned char*bp=B+(size_t)t*S;
  for(int s=0;s<S;s++){float v=a[s];int k=0;
   if(s&&a[s-1]>v){v=a[s-1];k=1;} if(can2[s]&&a[s-2]>v){v=a[s-2];k=2;}
   float em=p[e[s]];if(bnd[s]&&star>em)em=star; b[s]=v+em;bp[s]=k;
   if(pb[s]>=0&&b[pb[s]]+skip>b[s]){b[s]=b[pb[s]]+skip;bp[s]=3;} }
  float*z=a;a=b;b=z;}
 int s=S-1;for(int t=N-1;t>=0;t--){ while(B[(size_t)t*S+s]==3)s=pb[s]; path[t]=s;int k=B[(size_t)t*S+s];if(k==1)s--;else if(k==2)s-=2;}
 free(a);free(b);free(B);return 0;}
