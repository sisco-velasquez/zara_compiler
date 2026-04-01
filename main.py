from lexer import Lexer, Token
from parser import Parser
from semantics import SemanticAnalyzer


# SYMBOL TABLE
class Symbol: #blueprint of a single variable entry
    def __init__(self, name, dtype, value=None):
        self.name = name      # stores the identifier
        self.dtype = dtype    # stores the data type
        self.value = value    # stores the variable

    def __repr__(self): # used for printing
        return f"<Symbol name={self.name}, type={self.dtype}, value={self.value}>"


class SymbolTable: #manages collection of variables
    def __init__(self):
        self.table = {}  # Dictionary to store symbols { "name": SymbolObject }

    def add(self, name, dtype, value=None):
        """Adds a new variable to the table."""
        if name in self.table:
            print(f"[Error] Variable '{name}' already declared.")
            return
        self.table[name] = Symbol(name, dtype, value)

    def update(self, name, value):
        """Updates the value of an existing variable."""
        if name not in self.table:
            print(f"[Error] Variable '{name}' not declared.")
            return
        self.table[name].value = value

    def get(self, name):
        """Retrieves a variable's details."""
        return self.table.get(name)

    def display(self):
        """Prints the entire table (for debugging)."""
        print("\n--- SYMBOL TABLE CONTENTS ---")
        for symbol in self.table.values():
            print(symbol)
        print("--------------------------------\n")


# ---------------------------------------------------
# BOTTOM-UP PARSER (Week 4)
# Uses Shift-Reduce logic to validate expressions (like math).
# ---------------------------------------------------

class BottomUpParser:
    def __init__(self, tokens):
        # We only care about math/values here, so we ignore semi-colons and braces
        self.tokens = [
            t for t in tokens
            if t.type not in ["SEMICOLON", "LBRACE", "RBRACE"]
        ]
        self.stack = [] # The parser stack
        self.pos = 0    # Current token position

    def parse(self):
        """Main loop: Shift tokens onto stack and Reduce them when possible."""
        print("\n--- Week 4: Bottom-Up (Shift-Reduce) Parsing ---")
        while self.pos < len(self.tokens) or self.can_reduce():
            if not self.reduce():
                if self.pos < len(self.tokens):
                    self.shift()
                else:
                    break # Stop if no more tokens and no reductions possible

        # If stack has only "E" (Expression), we won!
        if len(self.stack) == 1 and self.stack[0] == "E":
            print("  Result: Expression successfully reduced to 'E'.")
        else:
            print(f"  Result: Partial reduction. Current Stack: {self.stack}")

    def shift(self):
        """Push the next token onto the stack."""
        token = self.tokens[self.pos]
        self.stack.append(token.type)
        print(f"  Shift: {token.value}")
        self.pos += 1

    def can_reduce(self):
        """Checks if the top of the stack matches a grammar rule."""
        # Rule 1: Values become Expressions (E)
        if self.stack and self.stack[-1] in ["IDENTIFIER", "INTEGER", "FLOAT", "STRING"]:
            return True
        # Rule 2: E + E becomes E
        if len(self.stack) >= 3 and self.stack[-3:] == ["E", "OPERATOR", "E"]:
            return True
        return False

    def reduce(self):
        """Replaces a pattern on the stack with a non-terminal (E)."""
        # Reduce Rule 1: Literal -> E
        if self.stack and self.stack[-1] in ["IDENTIFIER", "INTEGER", "FLOAT", "STRING"]:
            print(f"  Reduce: {self.stack[-1]} -> E")
            self.stack[-1] = "E"
            return True
        
        # Reduce Rule 2: E OP E -> E
        if len(self.stack) >= 3 and self.stack[-3:] == ["E", "OPERATOR", "E"]:
            # Conflict Check: Don't reduce if the NEXT token is also an operator (order of operations)
            if self.pos < len(self.tokens) and self.tokens[self.pos].type == "OPERATOR":
                print(f"  Conflict detected at '{self.tokens[self.pos].value}': Choosing Shift over Reduce.")
                return False
            
            print("  Reduce: E OPERATOR E -> E")
            self.stack.pop() # Pop E
            self.stack.pop() # Pop Operator
            # The last E stays as the result
            return True
        return False


# ---------------------------------------------------
# MAIN EXECUTION BLOCK
# This is where the compiler starts running.
# ---------------------------------------------------

if __name__ == "__main__":
    # 1. Sample Code Input
    code = """
        integer x = 10;
        string msg = "morning";
    """

    # 2. Initialize Components
    lexer = Lexer()
    st = SymbolTable()
    analyzer = SemanticAnalyzer(st)

    # 3. LEXICAL ANALYSIS (Week 2)
    print("Starting Zara Compiler...")
    tokens = lexer.tokenize(code)

    # 4. SYNTAX ANALYSIS: Top-Down (Week 3)
    # This verifies the structure (grammar) of the code.
    tp = Parser(tokens)
    tp.parse()

    # 5. SYMBOL TABLE POPULATION (Week 5)
    # Manually adding variables to simulate the parser storing them.
    st.add("x", "integer", 10)
    st.add("msg", "string", "morning")
    st.add("name","string", "Afrine")
    st.add("marks", "array", [1, 2, 3])

    # 6. SEMANTIC ANALYSIS (Week 5)
    # Check if assigning '10' to 'x' is valid.
    try:
        analyzer.check_assignment("x", Token("INTEGER", "15", 2))
        
        # You can uncomment this next line to trigger an error for testing:
        # analyzer.check_assignment("x", Token("STRING", '"fail"', 2))
    except Exception as e:
        print(e)

    # 7. SYNTAX ANALYSIS: Bottom-Up (Week 4)
    # Parsing a math expression "x * 5 + 10"
    expr_tokens = lexer.tokenize("x * 5 + 10")
    bu = BottomUpParser(expr_tokens)
    bu.parse()

    # 8. Show Final Memory State
    st.display()