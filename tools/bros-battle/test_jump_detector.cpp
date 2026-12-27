#include "bros_jump_detector.h"
#include <cassert>
#include <cstdio>

int main() {
    using D = BrosJumpDetector;
    D detector;
    D::Sample s;
    assert(!detector.update(s,D::Profile::DreamTeam));
    s.valid=true;s.clock=100;s.first={45,1,true};
    assert(!detector.update(s,D::Profile::DreamTeam));
    s.clock=144;s.first={};assert(detector.update(s,D::Profile::DreamTeam));
    assert(!detector.update(s,D::Profile::DreamTeam));
    s.clock=206;s.second={59,2,true};assert(!detector.update(s,D::Profile::DreamTeam));
    s.clock=256;s.second={};assert(detector.update(s,D::Profile::DreamTeam));
    detector.reset();
    s={200,{26,1,true},{},true};assert(!detector.update(s,D::Profile::SuperstarSaga));
    s.clock=210;s.first={};assert(detector.update(s,D::Profile::SuperstarSaga));
    s.clock=264;s.second={48,2,true};assert(detector.update(s,D::Profile::SuperstarSaga));
    assert(!detector.update(s,D::Profile::SuperstarSaga));
    detector.reset();
    s={100,{6,1,true},{},true};assert(!detector.update(s,D::Profile::PaperJam));
    s.clock=108;assert(detector.update(s,D::Profile::PaperJam));
    constexpr uint32_t offsets[]{18,32,48,60,82};
    for(unsigned i=0;i<5;++i){
        s.first={1,i+2,true};s.clock=108+offsets[i]-5;
        assert(!detector.update(s,D::Profile::PaperJam));
        s.clock=108+offsets[i];assert(detector.update(s,D::Profile::PaperJam));
        assert(!detector.update(s,D::Profile::PaperJam));
    }
    detector.reset();
    s={100,{6,1,true},{},true};assert(!detector.update(s,D::Profile::PaperJam));
    s.clock=108;assert(detector.update(s,D::Profile::PaperJam));
    s.first={};s.clock=126;assert(!detector.update(s,D::Profile::PaperJam));
    assert(detector.stage==0);
    puts("PASS: three jump profiles, all landing sequences, lost-action guard, duplicate suppression");
}
