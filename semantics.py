class SemanticAnalyzer:

    def __init__(self, symbol_table):
        self.symbol_table = symbol_table

    def check_assignment(self, var_name, value_token):
        """Checks if assignment is valid """
        symbol = self.symbol_table.get(var_name)

        if not symbol:
            raise Exception(
                f"Semantic Error: Variable '{var_name}' not declared.")

        # Mapping Lexer types to Zara types
        type_map = {
            "INTEGER": "integer",
            "FLOAT": "float",
            "STRING": "string",
            "LBRACKET": "array"
        }

        val_type = type_map.get(value_token.type)

        # Strict Type Check (Requirement: No implicit conversions)
        if symbol.dtype != val_type:
            raise Exception(
                f"Semantic Error: Type Mismatch! Cannot assign {val_type} to {symbol.dtype} variable '{var_name}'."
            )

        print(
            f"Semantic Check Passed: {var_name} ({symbol.dtype}) matches {val_type}."
        )

    def check_stack_usage(self, var_name, operation):
        """Requirement: Handle stack type consistency"""
        symbol = self.symbol_table.get(var_name)
        if symbol.dtype != "stack":
            raise Exception(f"Semantic Error: {var_name} is not a stack.")
