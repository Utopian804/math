/* Seeded repair of binary strength-three arrays on 18 rows and 21 columns.
   Compile with a C99 compiler, e.g. cc -O3 -std=c99 -o ca_repair ca_repair.c.
   Usage: ca_repair seed.txt rng_seed steps trial best.txt. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>

enum { N=18,K=21,T=1330,P=190,ALL_PATTERNS=8*T };
typedef struct { short t; unsigned char bit; } Touch;
typedef struct { int row, col, row2; } Move;
static unsigned char matrix[N][K], initial[N][K], best_matrix[N][K];
static unsigned char values[N][T], count[T][8], cols[T][3];
static Touch touch[K][P];
static int holes[ALL_PATTERNS], index_of[ALL_PATTERNS], missing;
static uint32_t state;
enum { TOP=12, TOP_MASK=(1<<TOP)-1 };
static unsigned char weight[ALL_PATTERNS], frequency[1<<TOP];
static int top_word[K], twins, structure_cost;
static int global_mode;
/* For any chosen six rows, count unordered column pairs which agree up to
   complementation on the other twelve. A global penalty tracks every choice
   at once. If three columns agree there, their six mixed patterns fill the six
   rows. Every other lower column must split the two occurrences of each
   oriented mismatch in these three words: these constraints form a 6-cycle,
   leaving only two complementary words. Consequently (for K=21) the other
   18 columns all have different upper types; at most four share one class.
   Together with the seven-pair exclusion, a valid solution therefore has
   at most six colliding edges per split. See the note for the proof. */
enum { WORDS=1<<N, SPLITS=18564, INCLUSIONS=1188096 };
static int offsets[WORDS+1],cursor[WORDS],word[K],excess_all;
static unsigned short covers[INCLUSIONS],collisions[SPLITS];
static int stamp[SPLITS],epoch,hit[SPLITS],change[SPLITS];
static int bits(int x){return __builtin_popcount((unsigned)x);}
static int small_difference(int d){return bits(d)>N/2?d^(WORDS-1):d;}
static void build_splits(void) {
    int idx=0;
    for(int mask=0;mask<WORDS;++mask)if(bits(mask)==6) {
        for(int s=mask;;s=(s-1)&mask){++offsets[s+1];if(!s)break;}
    }
    for(int i=0;i<WORDS;++i)offsets[i+1]+=offsets[i];
    if(offsets[WORDS]!=INCLUSIONS)exit(6);
    memcpy(cursor,offsets,sizeof(cursor));
    for(int mask=0;mask<WORDS;++mask)if(bits(mask)==6) {
        for(int s=mask;;s=(s-1)&mask){covers[cursor[s]++]=(unsigned short)idx;if(!s)break;}
        ++idx;
    }
    if(idx!=SPLITS)exit(6);
}
static void init_all(void){
    memset(collisions,0,sizeof(collisions));excess_all=0;
    for(int c=0;c<K;++c){word[c]=0;for(int r=0;r<N;++r)word[c]|=matrix[r][c]<<r;}
    for(int c=0;c<K;++c)for(int j=0;j<c;++j){
        int d=small_difference(word[c]^word[j]);
        for(int i=offsets[d];i<offsets[d+1];++i){
            int k=covers[i];if(collisions[k]++>=6)++excess_all;
        }
    }
}
static int delta_all(int c,int mask,int apply) {
    ++epoch;if(epoch==INT_MAX){memset(stamp,0,sizeof(stamp));epoch=1;}
    int h=0,delta=0;
    for(int j=0;j<K;++j)if(j!=c){
        int orig=word[c]^word[j];
        for(int pass=0;pass<2;++pass){
            int d=small_difference(pass?(orig^mask):orig);
            for(int i=offsets[d];i<offsets[d+1];++i){
                int k=covers[i];
                if(stamp[k]!=epoch){stamp[k]=epoch;hit[h++]=k;change[k]=0;}
                change[k]+=pass?1:-1;
            }
        }
    }
    for(int i=0;i<h;++i){
        int k=hit[i],old=collisions[k],now=old+change[k];
        delta+=(now>6?now-6:0)-(old>6?old-6:0);
        if(apply)collisions[k]=(unsigned short)now;
    }
    if(apply){word[c]^=mask;excess_all+=delta;}
    return delta;
}

static int word_type(int x){return (x<(TOP_MASK^x))?x:(TOP_MASK^x);}
static int new_type(int r,int c,int r2) {
    int x=top_word[c];
    if(r<TOP)x^=1<<r;
    if(r2>=0 && r2<TOP)x^=1<<r2;
    return word_type(x);
}
static int twin_change(int r,int c,int r2){
    int a=word_type(top_word[c]),b=new_type(r,c,r2);
    return a==b?0:(frequency[b]%2)-(frequency[a]%2==0);
}
static int excess_twins(int n){return n>6?n-6:0;}

static uint32_t next_random(void) {
    state ^= state<<13; state ^= state>>17; state ^= state<<5;
    return state;
}
static void add_hole(int id) { index_of[id]=missing; holes[missing++]=id; }
static void remove_hole(int id) {
    int pos=index_of[id], last=holes[--missing];
    holes[pos]=last; index_of[last]=pos;
}
static int read_matrix(const char *path) {
    FILE *f=fopen(path,"r");
    if(!f)return 0;
    for(int r=0;r<N;++r) for(int c=0;c<K;++c) {
        int x;
        if(fscanf(f,"%d",&x)!=1 || (x!=0 && x!=1)){fclose(f);return 0;}
        initial[r][c]=(unsigned char)x;
    }
    int surplus;
    int exact=fscanf(f,"%d",&surplus)==EOF;
    fclose(f);return exact;
}
static void save_best(const char *name) {
    FILE *f=fopen(name,"w");
    if(!f){perror(name);exit(3);}
    for(int r=0;r<N;++r) for(int c=0;c<K;++c)
        fprintf(f,"%d%c",best_matrix[r][c],(c==K-1)?'\n':' ');
    if(fclose(f)!=0){perror(name);exit(3);}
}
static void initialize(void) {
    int d[K]={0}, t=0;
    memset(count,0,sizeof(count)); missing=0;
    if(global_mode)init_all();
    memset(frequency,0,sizeof(frequency)); twins=0;
    for(int c=0;c<K;++c) {
        int w=0;for(int r=0;r<TOP;++r)w|=matrix[r][c]<<r;
        top_word[c]=w;int type=word_type(w);
        twins+=frequency[type]%2;++frequency[type];
    }
    for(int i=0;i<K;++i)for(int j=i+1;j<K;++j)for(int k=j+1;k<K;++k,++t) {
        cols[t][0]=i;cols[t][1]=j;cols[t][2]=k;
        touch[i][d[i]++]=(Touch){t,4};
        touch[j][d[j]++]=(Touch){t,2};
        touch[k][d[k]++]=(Touch){t,1};
        for(int r=0;r<N;++r){
            unsigned p=4*matrix[r][i]+2*matrix[r][j]+matrix[r][k];
            values[r][t]=(unsigned char)p;++count[t][p];
        }
        for(int p=0;p<8;++p)if(!count[t][p])add_hole(8*t+p);
    }
}
static int cost(int row,int col,int row2,int guided) {
    /* A balanced swap contributes zero whenever the old patterns differ
       only in the flipped bit: in that case we exchange their occurrences. */
    int delta=0;
    for(int i=0;i<P;++i){
        Touch a=touch[col][i];
        int x=values[row][a.t], y=x^a.bit;
        if(row2>=0 && values[row2][a.t]==y)continue;
        const unsigned char *n=count[a.t];
        if(n[x]==1)delta+=guided?weight[8*a.t+x]:1;
        if(n[y]==0)delta-=guided?weight[8*a.t+y]:1;
        if(row2>=0){
            int z=values[row2][a.t];
            if(n[z]==1)delta+=guided?weight[8*a.t+z]:1;
            if(n[z^a.bit]==0)delta-=guided?weight[8*a.t+(z^a.bit)]:1;
        }
    }
    return delta;
}
static void flip(int r,int c) {
    if(global_mode)delta_all(c,1<<r,1);
    if(r<TOP){
        twins+=twin_change(r,c,-1);
        --frequency[word_type(top_word[c])];top_word[c]^=1<<r;
        ++frequency[word_type(top_word[c])];
    }
    matrix[r][c]^=1;
    for(int i=0;i<P;++i){
        Touch a=touch[c][i];int x=values[r][a.t], y=x^a.bit;
        if(--count[a.t][x]==0)add_hole(8*a.t+x);
        if(count[a.t][y]++==0)remove_hole(8*a.t+y);
        values[r][a.t]=y;
    }
}
static Move proposal(int id,unsigned steps) {
    int t=id/8, p=id%8, low=INT_MAX, ties=0;
    Move choice={-1,-1,-1};
    for(int r=0;r<N;++r) {
        int diff=values[r][t]^p;
        if(diff!=1 && diff!=2 && diff!=4)continue;
        int c=cols[t][diff==1?2:diff==2?1:0];
        int attempts=(steps%3==0)?3:1;
        for(int s=0;s<attempts;++s){
            int r2=-1;
            if(s){
                r2=(int)(next_random()%N);
                if(matrix[r][c]==matrix[r2][c])continue;
            }
            int score=cost(r,c,r2,structure_cost!=0);
            if(global_mode)score+=structure_cost*delta_all(c,(1<<r)^(r2>=0?1<<r2:0),0);
            else if(structure_cost)
                score+=structure_cost*(excess_twins(twins+twin_change(r,c,r2))-excess_twins(twins));
            if(score<low){low=score;ties=0;}
            if(score==low && next_random()%(++ties)==0)choice=(Move){r,c,r2};
        }
    }
    return choice;
}
int main(int argc,char **argv){
    if((argc!=6 && argc!=7) || !read_matrix(argv[1])){fputs("Invalid arguments or seed.\n",stderr);return 2;}
    state=(uint32_t)strtoul(argv[2],NULL,10); if(!state)state=1;
    unsigned steps=(unsigned)strtoul(argv[3],NULL,10);
    unsigned trial=(unsigned)strtoul(argv[4],NULL,10);
    structure_cost=argc==7?atoi(argv[6]):0;
    global_mode=structure_cost<0;
    if(global_mode){structure_cost=-structure_cost;build_splits();}
    memset(weight,1,sizeof(weight));
    memcpy(matrix,initial,sizeof(matrix));initialize();
    int start=missing,best=missing, best_score=missing+structure_cost*(global_mode?excess_all:excess_twins(twins));
    memcpy(best_matrix,matrix,sizeof(matrix));save_best(argv[5]);
    unsigned last=0,resets=0,executed=0;
    for(unsigned it=0;it<steps && missing;++it) {
        executed=it+1;
        if(it-last>512+16*(trial%16)){
            memcpy(matrix,best_matrix,sizeof(matrix));initialize();
            unsigned kicks=1+next_random()%(2+((resets/4)%9));
            for(unsigned j=0;j<kicks;++j){int r=next_random()%N,c=next_random()%K; flip(r,c);}
            last=it;++resets;
            if(!missing){best=0;memcpy(best_matrix,matrix,sizeof(matrix));break;}
        }
        if(structure_cost && it%20==19){
            for(int j=0;j<missing;++j)if(weight[holes[j]]<24)++weight[holes[j]];
            if(it%2000==1999)for(int j=0;j<ALL_PATTERNS;++j)weight[j]=1+weight[j]/2;
        }
        int id=holes[next_random()%missing];
        Move move=proposal(id,it);
        if(move.row<0 || next_random()%100<(1+trial%9)){
            move.row=next_random()%N;move.col=next_random()%K;move.row2=-1;
        }
        int expected=missing+cost(move.row,move.col,move.row2,0);
        flip(move.row,move.col);
        if(move.row2>=0)flip(move.row2,move.col);
        if(expected!=missing){fputs("Incremental cost mismatch\n",stderr);return 4;}
        int score=missing+structure_cost*(global_mode?excess_all:excess_twins(twins));
        if(score<best_score || (score==best_score && missing<best)){best_score=score;best=missing;memcpy(best_matrix,matrix,sizeof(matrix));last=it;}
        if(it%1024==1023){
            int old=missing,old_twins=twins,old_excess=excess_all;initialize();
            if(old!=missing || old_twins!=twins || old_excess!=excess_all){fputs("Independent rebuild mismatch\n",stderr);return 4;}
        }
    }
    memcpy(matrix,best_matrix,sizeof(matrix));initialize();
    if(missing!=best){fputs("Best score mismatch\n",stderr);return 4;}
    save_best(argv[5]);
    printf("%d,%d,%u,%u\n",start,best,executed,resets);
    return 0;
}
