// Direct component test of the DPC4 ChampSim constructor and RegisterAllocator.
// Numeric IDs are from pin_ids.csv. No changes to the simulator source.
#include <cassert>
#include <iostream>
#include "register_allocator.h"

void direction(const char* name, uint8_t rip, uint8_t flags) {
  input_instr t{};
  t.ip = 0x1000;
  t.is_branch = t.branch_taken = true;
  t.destination_registers[0] = rip;
  t.source_registers[0] = flags;
  t.source_registers[1] = rip;
  ooo_model_instr i(0, t);
  std::cout << name << " is_branch=" << i.is_branch << " taken=" << i.branch_taken
            << " conditional=" << (i.branch == BRANCH_CONDITIONAL)
            << " NOT_BRANCH=" << (i.branch == NOT_BRANCH) << '\n';
  assert(i.is_branch && i.branch_taken == (rip == 26));
  assert(i.branch == (rip == 26 ? BRANCH_CONDITIONAL : NOT_BRANCH));
}

void pair_check(const char* name, int dst, int src, bool expected) {
  RegisterAllocator alloc(32);
  auto prod = alloc.rename_dest_register(dst, 1);
  auto cons = alloc.rename_src_register(src);
  std::cout << name << " same_phys=" << (prod == cons)
            << " consumer_ready=" << alloc.isValid(cons) << " ISA_wait=" << expected << '\n';
  assert(!alloc.isValid(prod));
  assert((prod == cons) == (dst == src));
  assert(alloc.isValid(cons) == (dst != src));
}

int main() {
  direction("3.22_4.0", 26, 25);
  direction("4.4_4.5", 42, 41);
  pair_check("RAX_to_RAX", 10, 10, true);
  pair_check("EAX_to_RAX", 56, 10, true);
  pair_check("RAX_to_EAX", 10, 56, true);
  pair_check("AL_to_AH", 27, 28, false);
  pair_check("AL_to_AX", 27, 29, true);
  RegisterAllocator alloc(32);
  auto old = alloc.rename_dest_register(10, 1);
  auto fresh = alloc.rename_dest_register(56, 2);
  auto reader = alloc.rename_src_register(10);
  alloc.complete_dest_register(fresh);
  std::cout << "RAX_then_EAX_to_RAX stale=" << (old == reader)
            << " consumer_ready=" << alloc.isValid(reader) << " ISA_wait=0\n";
  assert(old == reader && !alloc.isValid(reader));
}
