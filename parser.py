from lexer import Lexer, Token
# Importing the TAC (Three-Address Code) generator 
from intermidiate import emit, new_temp, new_label, tac 

class Parser:
   
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0  # Current position in the token list
        # Load the first token immediately
        self.current_token = self.tokens[self.pos] if self.tokens else None

    def advance(self):
        """Move the cursor to the next token in the list."""
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = None # End of input

    def eat(self, token_type):
        """
        Verification Step:
        Checks if the current token matches what we expect (e.g., expected a ';').
        If yes, it consumes the token and moves on.
        If no, it crashes with a Syntax Error.
        """
        if self.current_token and self.current_token.type == token_type:
            self.advance()
        else:
            line = getattr(self.current_token, 'line', 'Unknown')
            raise SyntaxError(
                f"Expected {token_type} but found {self.current_token} at Line {line}"
            )

    def parse(self):#acts as the main loop keeps reading the statements until no tokens are left
        print("--- Starting Parsing ---")
        statements = []
        while self.current_token is not None:
            stmt = self.statement()
            if stmt:
                statements.append(stmt)
        return statements


    # GRAMMAR RULES
    # This section decides which rule to apply based on the keyword.

    def statement(self):
        """Router: Decides what kind of statement is coming next."""
        token = self.current_token
        
        #  Variable Declaration (e.g., 'integer x = 10;')
        if token.type == "KEYWORD" and token.value in ("integer", "float", "string", "array", "stack"):
            return self.variable_decl()
        
        #  If Statement (e.g., 'if (x > 5) { ... }')
        elif token.type == "KEYWORD" and token.value == "if":
            return self.if_statement()
        
        #  Do-While Loop (e.g., 'do { ... } while (x > 0);')
        elif token.type == "KEYWORD" and token.value == "do":
            return self.do_while_statement()
        
        # Method Declaration (e.g., 'method myFunc() { ... }')
        elif token.type == "KEYWORD" and token.value == "method":
            return self.method_decl()
        
        #  Assignment (e.g., 'x = 20;')
        elif token.type == "IDENTIFIER":
            return self.assignment()
        
        else:
            line = getattr(token, 'line', 'Unknown')
            raise SyntaxError(f"Unexpected token: {token} at Line {line}")


    # Specific Rule Implementations
   

    def variable_decl(self):
        print(f"Parsing Variable Declaration ({self.current_token.value})...")
        var_type = self.current_token.value # e.g., 'integer'
        self.advance() 

        var_token = self.current_token
        var_name = var_token.value          # e.g., 'x'
        self.eat("IDENTIFIER")              # Check for name
        self.eat("OPERATOR")                # Check for '='

        # Capture the value being assigned
        if self.current_token.type in ("INTEGER", "FLOAT", "STRING"):
            value_token = self.current_token
            value = value_token.value
            self.advance()
        elif self.current_token.type == "LBRACKET":  # Array literal [1, 2]
            value = self.parse_array_literal()
        else:
            raise SyntaxError(f"Expected value, found {self.current_token}")

        self.eat("SEMICOLON")               # Check for ';'

        # Generate TAC ---
        #  Create a temporary variable (t0, t1...)
        temp = new_temp()
        # Assign the value to the temp variable (t0 = 10)
        emit(f"{temp} = {value}")
        #  Assign the temp variable to the real variable (x = t0)
        emit(f"{var_name} = {temp}")
        # ----------------------------

        print(" -> Variable Declaration Parsed Successfully")
        return "VarDecl"

    def assignment(self):
        print(f"Parsing Assignment for {self.current_token.value}...")
        var_token = self.current_token
        var_name = var_token.value
        self.eat("IDENTIFIER")
        self.eat("OPERATOR")  # '='

        # Capture value
        if self.current_token.type in ("INTEGER", "FLOAT", "STRING", "IDENTIFIER"):
            value_token = self.current_token
            value = value_token.value
            self.advance()
        else:
            raise SyntaxError(f"Expected value, found {self.current_token}")

        self.eat("SEMICOLON")

        # Generate TAC ---
        temp = new_temp()
        emit(f"{temp} = {value}")
        emit(f"{var_name} = {temp}")
        # ----------------------------

        print(" -> Assignment Parsed Successfully")
        return "Assignment"

    def method_decl(self):
        print("Parsing Method Declaration...")
        self.eat("KEYWORD")  # 'method'
        method_name = self.current_token.value
        self.eat("IDENTIFIER")
        self.eat("LPAREN")
        self.eat("RPAREN")

        # --- Week 7: Generate TAC ---
        method_label = new_label()
        emit(f"{method_label}:  # method {method_name} entry")
        # ----------------------------

        self.parse_block()  # This parses the code inside { ... }

        emit(f"# End of method {method_name}")
        print(" -> Method Parsed Successfully")
        return "Method"

    def if_statement(self):
        print("Parsing If Statement...")
        self.eat("KEYWORD")  # 'if'
        self.eat("LPAREN")
        condition = self.parse_simple_condition()
        self.eat("RPAREN")

        # --- Week 7: Generate TAC ---
        # Create labels to jump to
        label_true = new_label()
        label_end = new_label()
        
        # If x > 5 goto L1
        emit(f"if {condition} goto {label_true}")
        # ----------------------------

        self.parse_block() # The code to run if true

        emit(f"{label_true}:  # If block end")
        print(" -> If Statement Parsed Successfully")
        return "IfStmt"

    def do_while_statement(self):
        print("Parsing Do-While Statement...")
        self.eat("KEYWORD")  # 'do'

        # --- Week 7: Generate TAC ---
        start_label = new_label()
        end_label = new_label()
        emit(f"{start_label}:  # do-while start")
        # ----------------------------

        self.parse_block() # The code inside the loop

        self.eat("KEYWORD")  # 'while'
        self.eat("LPAREN")
        condition = self.parse_simple_condition()
        self.eat("RPAREN")
        self.eat("SEMICOLON")

        # --- Week 7: Generate TAC ---
        # If x > 0, jump back to the start label
        emit(f"if {condition} goto {start_label}")
        emit(f"{end_label}:  # do-while end")
        # ----------------------------

        print(" -> Do-While Parsed Successfully")
        return "DoWhile"

   
    # Helpers
    def parse_block(self):
        """Parses a block of code enclosed in { curly braces }."""
        self.eat("LBRACE")
        # Keep parsing statements until we hit the closing brace
        while self.current_token.type != "RBRACE":
            self.statement()
        self.eat("RBRACE")

    def parse_array_literal(self):
        """Parses [1, 2, 3]"""
        self.eat("LBRACKET")
        values = []
        while self.current_token.type != "RBRACKET":
            values.append(self.current_token.value)
            self.advance()
            if self.current_token.type == "COMMA":
                self.advance()
        self.eat("RBRACKET")
        return f"[{', '.join(values)}]"

    def parse_simple_condition(self):
        """Return string representing simple condition (e.g., x > 5)"""
        left = self.current_token.value
        self.advance()
        
        if self.current_token.type == "OPERATOR":
            op = self.current_token.value
            self.advance()
        else:
            raise SyntaxError("Expected operator in condition")
            
        right = self.current_token.value
        self.advance()
        return f"{left} {op} {right}"


# ---------------------------------------
# TEST DRIVER
# ---------------------------------------
if __name__ == "__main__":
    code = """
        integer x = 10;
        method myFunc() { 
            x = 20;
        }
        if (x > 5) { 
            x = 5;
        }
        do { 
            x = 100;
        } while (x > 0);
    """

    print(f"--- Code Input ---\n{code}\n")

    # Tokenize
    lexer = Lexer()
    tokens = lexer.tokenize(code)

    # Parse
    parser = Parser(tokens)
    parser.parse()

    # Print the Intermediate Code
    print("\n--- Generated TAC (Intermediate Code) ---")
    for line in tac:
        print(line)