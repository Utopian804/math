/* Search under an order-three action consisting of six three-cycles on rows.
   Each normalized word represents its three shifts and their complements.
   Optional stationary rows and a file of anchor triples handle fixed columns.
   Decision target is seven orbits. A finite node budget leaves surviving
   branches open. Compile: cc -O3 -std=c99 -o threefold threefold.c */
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <limits.h>
enum { R=18, FULL=(1<<18)-1, MAX_ORBITS=44000, TARGET=7 };
typedef struct { int w[3]; } Orbit;
static Orbit orbit[MAX_ORBITS];
static int total,lo_mask,hi_mask,stationary,cycles=6;
static int front[TARGET+1][MAX_ORBITS],chosen[TARGET];
static uint64_t visited,cap;
static int best,solution,exhausted;

static int rotate(int x){return ((x&lo_mask)<<1)|((x&hi_mask)>>2)|(x&stationary);}
static int canonical(int x){
    int m=FULL;
    for(int j=0;j<3;++j){if(x<m)m=x;if((x^FULL)<m)m=x^FULL;x=rotate(x);}
    return m;
}
static int split(int x,int group){return (x&group)!=0 && (x&group)!=group;}
static int triple(int x,int y,int z){
    return split(z,x&y)&&split(z,(x^FULL)&y)&&split(z,x&(y^FULL))&&split(z,FULL^(x|y));
}
static int twice(int i,int j){
    const Orbit *a=&orbit[i],*b=&orbit[j];
    for(int h=0;h<3;++h)if(!triple(a->w[0],a->w[1],b->w[h]))return 0;
    return 1;
}
static int compatible(int i,int j){return twice(i,j)&&twice(j,i);}
static int distinct(int i,int j,int k){
    const Orbit *a=&orbit[i],*b=&orbit[j],*c=&orbit[k];
    for(int x=0;x<3;++x)for(int y=0;y<3;++y)
        if(!triple(a->w[0],b->w[x],c->w[y]))return 0;
    return 1;
}
static int target=TARGET, total_fixed=0, base[3], extra_fixed, fixed_selected[10];

static int consistent_extra(int fi,int cols[],int n){
    for(int i=0;i<n;++i)for(int j=0;j<i;++j)
        if(!triple(fi,cols[i],cols[j]))return 0;
    return 1;
}
static int finish_extra(int *pool,int n,int start,int left,int *actual,int a){
    if(!left)return 1;
    for(int i=start;i<=n-left;++i){
        int x=pool[i];if(!consistent_extra(x,actual,a))continue;
        actual[a]=x;fixed_selected[total_fixed-left]=x;
        if(finish_extra(pool,n,i+1,left-1,actual,a+1))return 1;
    }
    return 0;
}
static int accepts_leaf(void){
    if(!extra_fixed)return 1;
    int actual[21],n=3;
    memcpy(actual,base,sizeof(base));
    for(int i=0;i<target;++i)for(int h=0;h<3;++h)actual[n++]=orbit[chosen[i]].w[h];
    int candidate[1<<12],k=0,b=R-2*cycles;
    /* Globally complement each fixed column so its first bit is zero. */
    for(int x=0;x<(1<<b);x+=2){
        int word=0;
        for(int j=0;j<cycles;++j)if((x>>j)&1)word|=7<<(3*j);
        word|=(x>>cycles)<<(3*cycles);
        if(consistent_extra(word,actual,n))candidate[k++]=word;
    }
    return finish_extra(candidate,k,0,extra_fixed,actual,n);
}
static int fixed_check_pair(int x,int y){
    for(int f=0;f<3;++f)for(int h=0;h<3;++h)
        if(!triple(base[f],orbit[x].w[0],orbit[y].w[h]))return 0;
    return 1;
}
static int fixed_check_one(int i){
    const int x=orbit[i].w[0],y=orbit[i].w[1];
    for(int j=0;j<3;++j){
        if(!triple(x,y,base[j]))return 0;
        for(int k=0;k<j;++k)if(!triple(base[j],base[k],x))return 0;
    }
    return 1;
}

static void search(int depth,int n){
    if(solution||exhausted||n<target-depth)return;
    int *cur=front[depth],*next=front[depth+1];
    for(int a=0;a<n && n-a>=target-depth;++a){
        if(++visited>cap){exhausted=1;return;}
        int x=cur[a];chosen[depth]=x;
        if(best<depth+1){best=depth+1;}
        if(depth+1==target){if(accepts_leaf()){solution=1;return;}continue;}
        int count=0;
        for(int b=a+1;b<n;++b){
            int y=cur[b];if(!compatible(x,y)||(total_fixed && !fixed_check_pair(x,y)))continue;
            int ok=1;
            for(int j=0;j<depth;++j)if(!distinct(chosen[j],x,y)){ok=0;break;}
            if(ok)next[count++]=y;
        }
        search(depth+1,count);
        if(solution||exhausted)return;
    }
}
static void initialize(void){
    stationary=FULL^((1<<(3*cycles))-1);
    for(int g=0;g<cycles;++g){lo_mask|=3<<(3*g);hi_mask|=4<<(3*g);}
    for(int x=0;x<=FULL;++x)if(canonical(x)==x){
        int y=rotate(x),z=rotate(y);
        if(!triple(x,y,z))continue;
        if(total==MAX_ORBITS){fputs("orbit overflow\n",stderr);exit(3);}
        orbit[total++]=(Orbit){{x,y,z}};
    }
}
static int find(int w){
    int a=0,b=total;
    while(a<b){int m=(a+b)/2;if(orbit[m].w[0]<w)a=m+1;else b=m;}
    if(a==total || orbit[a].w[0]!=w){fputs("anchor missing\n",stderr);exit(3);}
    return a;
}
int main(int argc,char **argv){
    if(argc!=3 && argc!=4 && argc!=6){fputs("Usage: threefold nodes-per-anchor rng [number-of-row-3-cycles [fixed-columns anchor-file]]\n",stderr);return 2;}
    if(argc>=4)cycles=atoi(argv[3]);if(cycles<1 || cycles>6)return 2;
    cap=(uint64_t)strtoull(argv[1],NULL,10);uint32_t rng=(uint32_t)strtoul(argv[2],NULL,10);
    initialize();printf("orbits %d\n",total);
    if(argc==6){
        total_fixed=atoi(argv[4]);
        if(total_fixed<3 || total_fixed>9 || total_fixed%3 || cycles<3 || cycles>5)return 2;
        target=(21-total_fixed)/3;extra_fixed=total_fixed-3;
        FILE *in=fopen(argv[5],"r");
        if(!in){perror(argv[5]);return 2;}
        int id=0;
        while(fscanf(in,"%d%d%d",&base[0],&base[1],&base[2])==3){
            for(int j=0;j<3;++j)fixed_selected[j]=base[j];
            if(!triple(base[0],base[1],base[2]))return 3;
            int n=0;
            for(int j=0;j<total;++j)if(fixed_check_one(j))front[0][n++]=j;
            visited=0;best=0;exhausted=0;search(0,n);
            printf("anchor=%d fixed=%d eligible=%d visits=%llu prefix=%d status=%s\n",id++,total_fixed,n,
                   (unsigned long long)visited,best,solution?"SAT":exhausted?"LIMIT":"EXHAUSTIVE");
            if(solution){
                for(int r=0;r<R;++r){
                    for(int j=0;j<total_fixed;++j)printf("%d ",(fixed_selected[j]>>r)&1);
                    for(int j=0;j<target;++j)for(int h=0;h<3;++h)printf("%d ",(orbit[chosen[j]].w[h]>>r)&1);
                    putchar('\n');
                }
                break;
            }
        }
        fclose(in);return 0;
    }
    int fixed=R-3*cycles;
    for(int n0=0;n0<=cycles;++n0)for(int n1=1;n1<=cycles;++n1)for(int n2=1;n2<=cycles;++n2)
    for(int h=0;h<=fixed;++h){
        int n3=cycles-n0-n1-n2;if(n3<0 || n3+h==0 || n0+fixed-h==0)continue;
        if(n0>n3 || (n0==n3 && n1>n2) || (n0==n3 && n1==n2 && h>fixed-h))continue;
        const int counts[4]={n0,n1,n2,n3},words[4]={0,1,3,7};
        int x=((1<<h)-1)<<(3*cycles),pos=0;
        for(int t=0;t<4;++t)for(int h=0;h<counts[t];++h,++pos)x|=words[t]<<(3*pos);
        int anchor=find(canonical(x)),n=0;
        for(int j=0;j<total;++j)if(j!=anchor && compatible(anchor,j))front[1][n++]=j;
        if(rng)for(int j=n-1;j>0;--j){
            rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;
            int p=rng%(j+1),tmp=front[1][j];front[1][j]=front[1][p];front[1][p]=tmp;
        }
        chosen[0]=anchor;visited=0;best=1;exhausted=0;
        search(1,n);
        printf("%d,%d,%d,%d h=%d eligible=%d visits=%llu prefix=%d status=%s\n",n0,n1,n2,n3,h,n,
             (unsigned long long)visited,best,solution?"SAT":exhausted?"LIMIT":"EXHAUSTIVE");
        fflush(stdout);
        if(solution){
            for(int r=0;r<R;++r){for(int j=0;j<TARGET;++j)for(int s=0;s<3;++s)
                printf("%d ",(orbit[chosen[j]].w[s]>>r)&1);putchar('\n');}
            return 0;
        }
    }
    return 0;
}
