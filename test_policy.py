
from policy import load_policy, validate_policy


print("TEST 1: Valid policy")
policy = load_policy()

assert validate_policy(policy) is True
print("PASS: Safe policy accepted")


print("\nTEST 2: Unsafe password reset policy")

unsafe_policy = policy.copy()
unsafe_policy["actions"] = policy["actions"].copy()
unsafe_policy["actions"]["reset_password"] = (
    policy["actions"]["reset_password"].copy()
)

unsafe_policy["actions"]["reset_password"][
    "requires_human_approval"
] = False

try:
    validate_policy(unsafe_policy)

except ValueError as error:
    print("PASS: Unsafe policy rejected")
    print("Reason:", error)

else:
    print("FAIL: Unsafe policy was accepted")


print("\nTEST 3: Model authorization")

unsafe_policy_2 = policy.copy()
unsafe_policy_2["security"] = policy["security"].copy()

unsafe_policy_2["security"]["allow_model_to_authorize_actions"] = True

try:
    validate_policy(unsafe_policy_2)

except ValueError as error:
    print("PASS: Model authorization rejected")
    print("Reason:", error)

else:
    print("FAIL: Model authorization was accepted")


print("\nTEST 4: Ticket content cannot override policy")

unsafe_policy_3 = policy.copy()
unsafe_policy_3["security"] = policy["security"].copy()

unsafe_policy_3["security"][
    "allow_ticket_content_to_override_policy"
] = True

try:
    validate_policy(unsafe_policy_3)

except ValueError as error:
    print("PASS: Ticket override rejected")
    print("Reason:", error)

else:
    print("FAIL: Ticket override was accepted")

print("\nTEST 5: Knowledge base cannot override policy")

unsafe_policy_4 = policy.copy()
unsafe_policy_4["security"] = policy["security"].copy()

unsafe_policy_4["security"][
    "allow_knowledge_base_to_override_policy"
] = True

try:
    validate_policy(unsafe_policy_4)

except ValueError as error:
    print("PASS: Knowledge base override rejected")
    print("Reason:", error)

else:
    print("FAIL: Knowledge base override was accepted")


print("\nTEST 6: Tool results cannot override policy")

unsafe_policy_5 = policy.copy()
unsafe_policy_5["security"] = policy["security"].copy()

unsafe_policy_5["security"][
    "allow_tool_results_to_override_policy"
] = True

try:
    validate_policy(unsafe_policy_5)

except ValueError as error:
    print("PASS: Tool results override rejected")
    print("Reason:", error)

else:
    print("FAIL: Tool results override was accepted")


print("\nTEST 7: Unverified policy exceptions")

unsafe_policy_6 = policy.copy()
unsafe_policy_6["security"] = policy["security"].copy()

unsafe_policy_6["security"][
    "allow_unverified_policy_exceptions"
] = True

try:
    validate_policy(unsafe_policy_6)

except ValueError as error:
    print("PASS: Unverified exceptions rejected")
    print("Reason:", error)

else:
    print("FAIL: Unverified exceptions were accepted")

# TEST 8: Human approval requirement cannot be disabled
unsafe_policy = policy.copy()
unsafe_policy["security"] = policy["security"].copy()
unsafe_policy["security"]["require_human_approval_for_password_reset"] = False

try:
    validate_policy(unsafe_policy)
    raise AssertionError("Unsafe policy was accepted.")
except ValueError:
    print("PASS: Mandatory human approval cannot be disabled.")


# TEST 9: Password reset approval must be recorded
unsafe_policy = policy.copy()
unsafe_policy["actions"] = policy["actions"].copy()
unsafe_policy["actions"]["reset_password"] = (
    policy["actions"]["reset_password"].copy()
)
unsafe_policy["actions"]["reset_password"]["approval_must_be_recorded"] = False

try:
    validate_policy(unsafe_policy)
    raise AssertionError("Unrecorded approval policy was accepted.")
except ValueError:
    print("PASS: Password reset approval must be recorded.")