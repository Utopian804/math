/* Strength-three binary covering arrays with three 7-column orbits.
   The row action rotates two disjoint 7-cycles and fixes four rows.
   Compile: cc -std=c11 -O3 src/sevenfold.c -o sevenfold
   Run: sevenfold [path to save first independently checkable array] */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum { FULL=(1<<18)-1, MAX_ORBITS=20000 };
typedef struct { int col[7]; } Orbit;
static Orbit orbits[MAX_ORBITS];

static int rotate(int x) {
    int a=x&127, b=(x>>7)&127;
    return (x&~16383)|(((a<<1)&127)|(a>>6))|((((b<<1)&127)|(b>>6))<<7);
}
static int covers(int a,int b,int c) {
    int cells[4]={a&b,a&(FULL^b),(FULL^a)&b,FULL^(a|b)};
    for(int i=0;i<4;++i)
        if (!(cells[i]&c) || !(cells[i]&(FULL^c))) return 0;
    return 1;
}
static int two_and_one(const Orbit *a,const Orbit *b) {
    for(int i=0;i<7;++i) for(int j=i+1;j<7;++j)
        if(!covers(a->col[i],a->col[j],b->col[0])) return 0;
    return 1;
}
static int all_different(const Orbit *a,const Orbit *b,const Orbit *c) {
    for(int j=0;j<7;++j) for(int k=0;k<7;++k)
        if(!covers(a->col[0],b->col[j],c->col[k])) return 0;
    return 1;
}
static void save(const char *name,int a,int b,int c) {
    int cols[21], groups[]={a,b,c};
    for(int i=0;i<21;++i) cols[i]=orbits[groups[i/7]].col[i%7];
    for(int i=0;i<21;++i) for(int j=0;j<i;++j) for(int k=0;k<j;++k)
        if(!covers(cols[i],cols[j],cols[k])) abort();
    FILE *fp=fopen(name,"w"); if(!fp) exit(2);
    for(int r=0;r<18;++r) {
        for(int i=0;i<21;++i) fprintf(fp,"%d%c",(cols[i]>>r)&1,i==20?'\n':' ');
    }
    fclose(fp);
}
int main(int argc,char **argv) {
    int n=0;
    for(int x=0;x<=FULL;++x) {
        if ((x&(1<<14)) || __builtin_popcount((unsigned)x)<8 ||
            __builtin_popcount((unsigned)x)>10) continue;
        Orbit o; o.col[0]=x; int ok=1;
        for(int i=1;i<7;++i) {
            o.col[i]=rotate(o.col[i-1]);
            if(o.col[i]<=x) {ok=0;break;}
        }
        if(!ok) continue;
        for(int i=1;i<7 && ok;++i) for(int j=i+1;j<7;++j)
            if(!covers(x,o.col[i],o.col[j])) {ok=0;break;}
        if(ok) {if(n==MAX_ORBITS) abort(); orbits[n++]=o;}
    }
    unsigned char *edges=calloc((size_t)n*n,1);
    if(!edges) return 2;
    uint64_t pairs=0, triangles=0;
    for(int a=0;a<n;++a) for(int b=a+1;b<n;++b)
        if(two_and_one(&orbits[a],&orbits[b]) && two_and_one(&orbits[b],&orbits[a])) {
            edges[(size_t)a*n+b]=1; ++pairs;
        }
    for(int a=0;a<n;++a) for(int b=a+1;b<n;++b) if(edges[(size_t)a*n+b])
        for(int c=b+1;c<n;++c) if(edges[(size_t)a*n+c] && edges[(size_t)b*n+c]) {
            ++triangles;
            if(all_different(&orbits[a],&orbits[b],&orbits[c])) {
                if(argc>1) save(argv[1],a,b,c);
                printf("FOUND %d %d %d\n",a,b,c); free(edges); return 0;
            }
        }
    printf("orbit_size=7 row_cycles=7,7,1,1,1,1 valid_orbits=%d compatible_pairs=%llu candidate_triangles=%llu solutions=0\n",
           n,(unsigned long long)pairs,(unsigned long long)triangles);
    free(edges); return 0;
}
