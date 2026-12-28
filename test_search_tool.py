from tools import search_knowledge


print("TEST 1: Empty query")

try:
    search_knowledge("")
    print("FAIL: Empty query was accepted")
except ValueError as error:
    print("PASS:", error)


print("\nTEST 2: Zero results limit")

try:
    search_knowledge("password", top_k=0)
    print("FAIL: Zero limit was accepted")
except ValueError as error:
    print("PASS:", error)


print("\nTEST 3: Exceeded results limit")

try:
    search_knowledge("password", top_k=6)
    print("FAIL: Limit above 5 was accepted")
except ValueError as error:
    print("PASS:", error)


print("\nALL SEARCH TOOL TESTS COMPLETED")