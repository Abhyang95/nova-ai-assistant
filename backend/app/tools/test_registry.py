from app.tools.registry import execute_tool


print("================================")
print("TEST 1")
print("================================")

result = execute_tool(
    tool_name="calculator",
    arguments={
        "expression": "245 * 37"
    }
)

print(result)


print()
print("================================")
print("TEST 2")
print("================================")

result = execute_tool(
    tool_name="calculator",
    arguments={
        "expression": "100 + 250"
    }
)

print(result)


print()
print("================================")
print("TEST 3")
print("================================")

result = execute_tool(
    tool_name="calculator",
    arguments={
        "expression": "(500 - 125) / 5"
    }
)

print(result)


print()
print("================================")
print("TEST 4")
print("================================")

result = execute_tool(
    tool_name="unknown_tool",
    arguments={}
)

print(result)