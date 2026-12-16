def calculation(a,b,operation):
    if operation == "+":
        return a + b
    elif operation == "-":
        return a - b
    elif operation == "*":
        return a * b
    elif operation == "/":
        if b ==0:
            raise ValueError("Cannot divide by zero.")
        return a / b
    elif operation == "%":
        if b == 0:
            raise ValueError("Cannot perform modulo by zero.")
        return a % b
    else:
        raise ValueError("Invalid operation. Please use +, -, *, /, or %.")
calculation_tool = {
    "type": "function",
    "function": {
        "name": "calculation",
        "description": "Use this for exact arithmetic on two numbers.",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {
                    "type": "number",
                    "description": "The first number"
                },
                "b": {
                    "type": "number",
                    "description": "The second number"
                },
                "operation": {
                    "type": "string",
                    "enum": ["+", "-", "*", "/", "%"],
                    "description": "The math operation to perform"
                }
            },
            "required": ["a", "b", "operation"]
        }
    }
}
if __name__ == "__main__":
    a = float(input("Enter first number: "))
    b = float(input("Enter second number: "))
    operation = input("Enter operation (+, -, *, /, %): ")
    try:
        result = calculation(a, b, operation)
        print(f"Result: {result}")
    except ValueError as e:
        print(e)