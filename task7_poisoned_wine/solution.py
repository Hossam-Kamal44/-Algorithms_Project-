
BARREL_COUNT = 1000


def designWineTests(testers: int):
    # Step 1: Check if the testers are enough
    if testers < 0:
        raise ValueError("Number of testers cannot be negative")

    if 2 ** testers < BARREL_COUNT:
        return False, {}, {}

    # Step 2: Create an empty schedule for every tester
    schedule = {
        tester: []
        for tester in range(1, testers + 1)
    }

    # Step 3: Create the decoder
    decoder = {}

    # Step 4: Assign barrels to testers
    for barrel_id in range(1, BARREL_COUNT + 1):

        outcome = []

        for bit_index in range(testers):

            bit = (barrel_id >> bit_index) & 1

            outcome.append(bit)

            if bit == 1:
                schedule[bit_index + 1].append(barrel_id)

        decoder[tuple(outcome)] = barrel_id

    # Step 5: Return all results
    return True, schedule, decoder



def decodePoisonedBarrel(results, decoder):

    # Step 1: Convert tester results into binary values
    outcome = tuple(
        1 if is_dead else 0
        for is_dead in results
    )

    # Step 2: Check if this outcome exists
    if outcome not in decoder:
        return None

    # Step 3: Return the poisoned barrel ID
    return decoder[outcome]


