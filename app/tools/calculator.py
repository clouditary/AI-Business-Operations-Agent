def calculator (a: float, b: float , operation : str):
    if operation == "add":
        return a+b 
    elif operation == "subtract":
        return a-b 
    elif operation == "multiply":
        return a*b 
    elif operation == "divide":
        if b == 0:
            raise ValueError("cannot divide by zero")
        return a/b

    else:
        raise ValueError("unsupported operation") 
    