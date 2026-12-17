/* Compare all supported alignments exactly. For speed first bound the
   symmetric difference by the sum of the row (or column) count differences.
   This is a lower bound even though we omit the first and last padding rows.
   It can reject an alignment but never a possible match. */
#include <stdint.h>
#include <stddef.h>
#include <emmintrin.h>
static inline unsigned distance(const unsigned char *a,const unsigned char *b)
{
    __m128i v=_mm_sad_epu8(_mm_loadu_si128((const __m128i*)a),
                            _mm_loadu_si128((const __m128i*)b));
    return _mm_cvtsi128_si32(v)+_mm_cvtsi128_si32(_mm_srli_si128(v,8));
}
/* One 48-byte summary per drawing. Y is shared by both orientations. */
void project(const uint64_t *a,unsigned char *p) {
    for(unsigned i=0;i<48;i++)p[i]=0;
    for(unsigned side=0; side<2; side++, a+=6) {
        for(unsigned w=0;w<6;w++){
            uint64_t word=a[w];
            while(word){
                unsigned q=w*64+__builtin_ctzll(word);
                if(!side)p[q/18-1]++;
                p[16+16*side+q%18-1]++;
                word &= word-1;
            }
        }
    }
}
size_t overlaps(const uint64_t *prior, const uint16_t *areas, size_t n,
                const uint64_t *candidate, unsigned area, unsigned floor,
                uint32_t *indices, uint16_t *hits, const unsigned char *projs,
                const unsigned char *query, double *best)
{
    size_t count=0;
    for(size_t i=0;i<n;i++){
        unsigned total=areas[i]+area,max=0;
        /* A pair below both existing nearest scores cannot improve either.
           Always preserve every possible review hit, including rounding. */
        unsigned cut=floor;
        if(best){
            unsigned higher=(unsigned)((best[i]<best[n]?best[i]:best[n])*1000);
            if(higher>cut)cut=higher>919?919:higher;
        }
        unsigned limit=(total*cut+999+cut)/(1000+cut);
        if (areas[i]<limit||area<limit)continue;
        const unsigned char *p=projs+i*48;
        unsigned allow=total-2*limit;
        unsigned ys=0;
        for(int y=0;y<3;y++) if(distance(p,query+y)<=allow)ys|=1u<<y;
        if(!ys)continue;
        for(int side=0; side<2; side++){
            const uint64_t *a=prior+i*12+side*6;
            for(int mirror=0;mirror<2;mirror++) for(int x=0;x<3;x++){
                if(distance(p+16+side*16,query+18+mirror*18+x)>allow)continue;
                for(unsigned y=0;y<3;y++) if(ys&(1u<<y)){
                    const uint64_t *b=candidate+((y*3+x)*2+mirror)*6;
                    unsigned k=0;
                    for(int w=0;w<6;w++) k+=__builtin_popcountll(a[w]&b[w]);
                    if(k>max)max=k;
                }
            }
        }
        if(max>=limit){
            /* In the final audit only, avoid emitting a pair that neither
               improves a closest match nor approaches the review threshold. */
            if(best){
                double score=(double)max/(total-max);
                if(score<0.919 && score<=best[i] && score<=best[n])continue;
                if(score>best[i])best[i]=score;
                if(score>best[n])best[n]=score;
            }
            indices[count]=i;hits[count++]=max;
        }
    }
    return count;
}
