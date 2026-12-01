/* Complete order-five search for rows comprising 2 or 3 cycles of length 5.
   Compile with a C11 GCC/Clang compiler. The remaining column is fixed.
   Usage: fivefold [filename for a discovered witness]. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
enum { FULL=(1<<18)-1, MAX=27000 };
typedef struct {int w[5];} Orbit;
static Orbit cols[MAX];

static int cover(int a,int b,int c) {
    int cells[]={a&b,a&(FULL^b),(FULL^a)&b,FULL^(a|b)};
    for(int i=0;i<4;++i) if (!(cells[i]&c)||!(cells[i]&(FULL^c))) return 0;
    return 1;
}
static int rotate(int x,int cycles) {
    int out=x;
    for(int j=0;j<cycles;++j) {
        int shift=j*5, m=(x>>shift)&31;
        out^=(m^(((m<<1)&31)|(m>>4)))<<shift;
    }
    return out;
}
static int two_one(int a,int b) {
    for(int i=0;i<5;++i) for(int j=0;j<i;++j)
        if(!cover(cols[a].w[i],cols[a].w[j],cols[b].w[0])) return 0;
    return 1;
}
static int distinct(int a,int b,int c) {
    for(int j=0;j<5;++j) for(int k=0;k<5;++k)
        if(!cover(cols[a].w[0],cols[b].w[j],cols[c].w[k])) return 0;
    return 1;
}
static void witness(int f,int a,int b,int c,int d,const char *path) {
    int all[21],g[]={a,b,c,d}; all[20]=f;
    for(int i=0;i<20;++i) all[i]=cols[g[i/5]].w[i%5];
    for(int i=0;i<21;++i) for(int j=0;j<i;++j) for(int k=0;k<j;++k)
        if(!cover(all[i],all[j],all[k])) abort();
    FILE *fp=fopen(path,"w"); if(!fp) exit(2);
    for(int r=0;r<18;++r) for(int i=0;i<21;++i)
        fprintf(fp,"%d%c",(all[i]>>r)&1,i==20?'\n':' ');
    fclose(fp);
}
static int search(int cycles,int jones,int hones,const char *path) {
    int f=((1<<(5*jones))-1)|(((1<<hones)-1)<<(5*cycles)), n=0;
    for(int x=0;x<=FULL;++x) {
        int wt=__builtin_popcount((unsigned)x);
        if((x&(1<<(5*cycles)))||wt<8||wt>10) continue;
        Orbit o; o.w[0]=x; int ok=1;
        for(int j=1;j<5;++j) {
            o.w[j]=rotate(o.w[j-1],cycles);
            if (o.w[j]<=x || !cover(f,x,o.w[j])) {ok=0; break;}
        }
        if(!ok) continue;
        for(int j=1;j<5 && ok;++j) for(int k=1;k<j;++k)
            if(!cover(x,o.w[j],o.w[k])) {ok=0;break;}
        if(ok) {if(n==MAX) abort(); cols[n++]=o;}
    }
    unsigned char *edge=calloc((size_t)n*n+1,1);
    if(!edge) exit(2);
    uint64_t pairs=0,tri=0,four=0;
    for(int a=0;a<n;++a) for(int b=a+1;b<n;++b) {
        if(!two_one(a,b)||!two_one(b,a)) continue;
        int ok=1;
        for(int j=0;j<5;++j) if(!cover(f,cols[a].w[0],cols[b].w[j])) {ok=0;break;}
        if(ok) {edge[(size_t)a*n+b]=1; ++pairs;}
    }
    for(int a=0;a<n;++a) for(int b=a+1;b<n;++b) if(edge[(size_t)a*n+b])
        for(int c=b+1;c<n;++c) if(edge[(size_t)a*n+c]&&edge[(size_t)b*n+c]&&distinct(a,b,c)) {
            ++tri;
            for(int d=c+1;d<n;++d)
                if(edge[(size_t)a*n+d]&&edge[(size_t)b*n+d]&&edge[(size_t)c*n+d]) {
                    ++four;
                    if(distinct(a,b,d)&&distinct(a,c,d)&&distinct(b,c,d)) {
                        witness(f,a,b,c,d,path); printf("FOUND\n"); free(edge); return 1;
                    }
                }
        }
    printf("cycles=%d j=%d h=%d orbits=%d pairs=%llu triples=%llu fourth_candidates=%llu solutions=0\n",cycles,jones,hones,n,
        (unsigned long long)pairs,(unsigned long long)tri,(unsigned long long)four);
    fflush(stdout); free(edge); return 0;
}
int main(int argc,char **argv) {
    if(argc!=2) return 2;
    for(int m=2;m<=3;++m) for(int j=0;j<=m;++j) for(int h=0;h<=18-5*m;++h) {
        int q=18-5*m, w=5*j+h;
        if(w<8||w>10|| j>m-j || (j==m-j && h>q-h)) continue;
        if(search(m,j,h,argv[1])) return 0;
    }
    return 0;
}
