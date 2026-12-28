
import subprocess
import sys

tests = [
    "test_agent_security.py",
    "test_agent_routing.py",
    "test_agent_no_results.py",
    "test_agent_low_confidence.py",
    "test_agent_missing_info.py",
    "test_agent_major_outage.py",
    "test_agent_password_reset.py",
    "test_agent_low_relevance.py",
]

print("\nMUSAID - AGENT TEST SUITE")
print("=" * 50)

for test in tests:
    print(f"\nRunning: {test}")

    result = subprocess.run(
        [sys.executable, test],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        print("PASS:", test)
    else:
        print("FAIL:", test)
        print(result.stdout)
        print(result.stderr)
        sys.exit(1)

print("\n" + "=" * 50)
print("ALL AGENT TESTS PASSED!")
