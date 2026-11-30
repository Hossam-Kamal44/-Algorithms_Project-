# -- Task 7: Poisoned Wine
# Required technique: Divide and Conquer
#
# Idea:
#   - Every barrel number (1..1000) is written in binary.
#   - Tester number k (1..K) tastes every barrel whose k-th bit is 1.
#       tester 1 -> bit 0 (the right-most bit)
#       tester 2 -> bit 1
#       ...
#   - After 30 days: Dead = 1, Alive = 0. The pattern of dead/alive testers
#     is the binary number of the poisoned barrel.
#   - The schedule is built with recursion: at each level we DIVIDE the
#     candidate barrels into two groups using the current bit, then CONQUER
#     each group with the next bit.

BARREL_COUNT = 1000              # number of wine barrels
DAYS_UNTIL_FEAST = 35            # five weeks
DAYS_FOR_POISON_TO_WORK = 30     # poison kills exactly 30 days after tasting


def divideBarrels(barrels, bit_index, testers, schedule, outcome, decoder):
    """
    Divide and Conquer step.

    barrels   : list of candidate barrels that share the bits chosen so far
    bit_index : the bit we are looking at now (0 = tester 1, 1 = tester 2, ...)
    testers   : total number of testers (= total number of bits)
    schedule  : dict {tester number: list of barrels to taste} (filled here)
    outcome   : list of 0/1 values chosen so far (the code of this group)
    decoder   : dict {outcome tuple: barrel id} (filled here)
    """

    # Base case 1: no candidates in this group, nothing to do
    if len(barrels) == 0:
        return

    # Base case 2: all bits are used, so the group must hold exactly one barrel
    if bit_index == testers:
        if len(barrels) != 1:
            raise ValueError("Two barrels got the same code")
        decoder[tuple(outcome)] = barrels[0]
        return

    # DIVIDE: split the barrels into two groups using the current bit
    zero_group = []   # barrels whose current bit is 0 (this tester skips them)
    one_group = []    # barrels whose current bit is 1 (this tester tastes them)
    for barrel in barrels:
        if (barrel >> bit_index) & 1 == 1:
            one_group.append(barrel)
        else:
            zero_group.append(barrel)

    # The tester for this bit tastes every barrel in the "1" group
    schedule[bit_index + 1].extend(one_group)

    # CONQUER: solve both smaller groups using the next bit
    divideBarrels(zero_group, bit_index + 1, testers, schedule, outcome + [0], decoder)
    divideBarrels(one_group, bit_index + 1, testers, schedule, outcome + [1], decoder)


def designWineTests(testers: int):
    # Step 1: Check the input
    if type(testers) is not int:
        raise TypeError("Number of testers must be an integer")
    if testers < 0:
        raise ValueError("Number of testers cannot be negative")

    # Step 2: Check the time. All testers taste on day 0, the poison works on
    # day 30, and the feast is on day 35, so one round of testing is enough.
    if DAYS_FOR_POISON_TO_WORK > DAYS_UNTIL_FEAST:
        return False, {}, {}

    # Step 3: Check the capacity. Barrel numbers 1..1000 must fit in
    # 'testers' bits, so the biggest number must be smaller than 2^testers.
    # 10 testers: 2^10 = 1024 (enough)   8 testers: 2^8 = 256 (not enough)
    if BARREL_COUNT >= 2 ** testers:
        return False, {}, {}

    # Step 4: Create an empty schedule for every tester (numbered from 1)
    schedule = {}
    for tester in range(1, testers + 1):
        schedule[tester] = []

    # Step 5: Build schedule and decoder with Divide and Conquer
    decoder = {}
    all_barrels = list(range(1, BARREL_COUNT + 1))
    divideBarrels(all_barrels, 0, testers, schedule, [], decoder)

    # Step 6: Return all results
    return True, schedule, decoder



def decodePoisonedBarrel(results, decoder):
    # results: one value per tester (tester 1 first). True/1 = dead, False/0 = alive

    # Step 1: Convert tester results into binary values (Dead = 1, Alive = 0)
    outcome = tuple(1 if is_dead else 0 
                    for is_dead in results)

    # Step 2: Check if this outcome exists
    if outcome not in decoder:
        return None

    # Step 3: Return the poisoned barrel ID
    return decoder[outcome]


def simulateTasting(poisoned_barrel, schedule):
    # Logical simulation of day 30: a tester is dead if he tasted the poisoned barrel
    results = []
    for tester in sorted(schedule):
        results.append(poisoned_barrel in schedule[tester])
    return results
