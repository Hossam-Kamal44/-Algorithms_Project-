import random

from solution import (
    BARREL_COUNT,
    DAYS_FOR_POISON_TO_WORK,
    DAYS_UNTIL_FEAST,
    decodePoisonedBarrel,
    designWineTests,
    simulateTasting,
)


RANDOM_CASES = 3


def show_capacity_and_time():
    print("=" * 55)
    print("EED461 - TASK 7: POISONED WINE")
    print("=" * 55)

    possible_10, schedule_10, decoder_10 = designWineTests(10)
    possible_8, _, _ = designWineTests(8)

    print("\n1) CAPACITY CHECK")
    print(f"10 testers: {possible_10} (2^10 = 1024 outcomes for 1000 barrels)")
    print(f"8 testers : {possible_8} (2^8 = 256 outcomes for 1000 barrels)")
    print(f"Decoder entries with 10 testers: {len(decoder_10)}")

    print("\n2) TIME CHECK")
    print(f"Taste samples on day 0; results on day {DAYS_FOR_POISON_TO_WORK};")
    print(f"feast on day {DAYS_UNTIL_FEAST}.")
    print("The result is available before the feast.")

    return possible_10, schedule_10, decoder_10


def show_schedule_summary(schedule):
    print("\n3) TESTING SCHEDULE SUMMARY")
    print("Each tester tastes the barrels assigned to their binary bit.")

    for tester in sorted(schedule):
        barrels = schedule[tester]
        print(f"Tester {tester}: {len(barrels)} barrels")
        print(f"  First 10 barrel IDs: {barrels[:10]}")


def show_random_case(case_number, poisoned_barrel, schedule, decoder):
    # Simulate which testers die if this randomly selected barrel is poisoned.
    results = simulateTasting(poisoned_barrel, schedule)
    result_bits = [1 if is_dead else 0 for is_dead in results]

    dead_testers = [
        tester
        for tester, is_dead in zip(sorted(schedule), results)
        if is_dead
    ]
    alive_testers = [
        tester
        for tester, is_dead in zip(sorted(schedule), results)
        if not is_dead
    ]

    decoded_barrel = decodePoisonedBarrel(results, decoder)

    print(f"\nRANDOM CASE {case_number}")
    print("-" * 40)
    print("Input:")
    print("  Number of testers: 10")
    print("  Assumed poisoned barrel (random):", poisoned_barrel)

    print("Output after 30 days:")
    print("  Results (T1 to T10, 1=Dead, 0=Alive):", result_bits)
    print("  Dead testers:", dead_testers)
    print("  Alive testers:", alive_testers)
    print("  Decoded poisoned barrel:", decoded_barrel)
    print("  Correct identification:", decoded_barrel == poisoned_barrel)


def show_minimum_testers():
    # 2^9 = 512 < 1000, so 9 testers cannot work. 10 is the minimum.
    print("\n3b) MINIMUM NUMBER OF TESTERS")
    for testers in (9, 10):
        possible, _, _ = designWineTests(testers)
        print(f"{testers} testers: {possible} (2^{testers} = {2 ** testers})")


def verify_all_barrels(schedule, decoder):
    # Try every barrel from 1 to 1000 as the poisoned one and check the decoder.
    correct = 0
    for barrel in range(1, BARREL_COUNT + 1):
        results = simulateTasting(barrel, schedule)
        if decodePoisonedBarrel(results, decoder) == barrel:
            correct += 1

    print("\n5) FULL VERIFICATION")
    print(f"{correct}/{BARREL_COUNT} barrels identified correctly")


def main():
    possible, schedule, decoder = show_capacity_and_time()

    if not possible:
        print("Cannot run the random examples because 10 testers are insufficient.")
        return

    show_schedule_summary(schedule)
    show_minimum_testers()

    print("\n4) RANDOM TEST CASES")
    print(f"Selecting {RANDOM_CASES} different barrels at random from 1 to {BARREL_COUNT}.")

    # random.sample selects different barrel IDs in the same run.
    # A new set of random barrels is selected each time the program runs.
    random_barrels = random.sample(
        range(1, BARREL_COUNT + 1),
        RANDOM_CASES
    )

    for case_number, poisoned_barrel in enumerate(random_barrels, start=1):
        show_random_case(case_number, poisoned_barrel, schedule, decoder)

    verify_all_barrels(schedule, decoder)


if __name__ == "__main__":
    main()
