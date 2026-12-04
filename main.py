from app.graph.workflow import graph

user_input = input("Enter your request: ")

result = graph.invoke({
    "user_request": user_input
})

print("\nRepoGuardian AI:")
print(result["agent_response"])