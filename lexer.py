import re


# WEEK 2: LEXICAL ANALYSIS 


class Token: # acts as a simple container for the data
    def __init__(self, type_, value, line):
        self.type = type_   # e.g., "INTEGER", "KEYWORD"
        self.value = value
        self.line = line    # Tracks line number for error reporting

    def __repr__(self): # formats the token to look nice while printing
        return f"Token({self.type}, {self.value}, Line: {self.line})"


class Lexer: #acts as the engine of the program and uses regex to identify patterns
    def __init__(self):
        # Order matters: longest patterns first
        self.token_specs = [
            ("FLOAT",       r'\d+\.\d+'),
            ("INTEGER",     r'\d+'),
            ("STRING",      r'"[^"]*"'),
            ("KEYWORD",     r'\b(if|else|do|while|for|class|method|integer|float|string|array|stack)\b'),
            ("IDENTIFIER",  r'\b[A-Za-z_][A-Za-z_0-9]*\b'),
            ("OPERATOR",    r'==|=|\+|-|\*|/|>'),
            ("LPAREN",      r'\('),
            ("RPAREN",      r'\)'),
            ("LBRACE",      r'\{'),
            ("RBRACE",      r'\}'),
            ("LBRACKET",    r'\['),
            ("RBRACKET",    r'\]'),
            ("COMMA",       r','),
            ("SEMICOLON",   r';'),
            ("NEWLINE",     r'\n'),
            ("SKIP",        r'[ \t]+'),
            ("MISMATCH",    r'.'),  # Matches any other character (error)
        ]

        # Compile the regular expressions into one big pattern
        self.regex = re.compile("|".join(
            f"(?P<{name}>{pattern})" for name, pattern in self.token_specs
        ))

    def tokenize(self, code): #acts as a scanner it scans the code for every match in the rules
        tokens = []
        line_num = 1  # Start counting lines from 1

        for match in self.regex.finditer(code):
            type_ = match.lastgroup
            value = match.group()

            if type_ == "SKIP":
                continue

            if type_ == "NEWLINE":
                line_num += 1
                continue

            if type_ == "MISMATCH":
                raise RuntimeError(
                    f"Unexpected character: '{value}' at line {line_num}"
                )

            # Create a Token object and add it to the list
            tokens.append(Token(type_, value, line_num))

        return tokens


# ------------------------------------------------
# TESTING THE LEXER
# ------------------------------------------------
if __name__ == "__main__":
    code = '''
        integer y = 30;
        method myFunc() { 
            y= 20;
        }
    '''

    print("--- Testing Lexer ---")
    lexer = Lexer()
    tokens = lexer.tokenize(code)

    for t in tokens:
        print(t)