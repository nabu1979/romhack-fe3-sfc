# Mercenary split development runtime: failed first revision

The first split-development ROM (hash in failed-v1.json) was NOT delivered and must not be treated as working. At Ogma right normal fixture F180, the head/body and weapon objects were fragmented/displaced, with14,078 screen pixels changed instead of a hair-only change. Original left opponent objects remained intact. The matrix was stopped on this finding, so remaining intended cases were not validated.

The additional harness probe-oam.cpp reads OAM snapshots (544bytes) and logs existing PPU rangeOver/timeOver flags at each videoFrame callback. Core emulation code was not modified. Overflow flags appeared in the split run while baseline flags were0. These flags are evidence of runtime failure, not proof that the intended static14OBJ bound alone was exceeded: malformed object parsing can cause secondary overflow earlier in the frame sequence.

Private evidence remains in fe3-probe/split-runtime/. No ROM, firmware, raw state, screenshot or binary is committed. The animation object-stream/payload layout is a suspected cause based on malformed attributes, not established by this runtime report alone.
