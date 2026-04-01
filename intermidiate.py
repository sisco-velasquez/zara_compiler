# List to store all generated TAC
tac = []

# Emit a line of TAC
def emit(code):
    tac.append(code)
    print(f"TAC: {code}")  # optional, to see TAC immediately

# Temporary variable counter
temp_count = 0
def new_temp():
    global temp_count
    name = f"t{temp_count}"
    temp_count += 1
    return name

# Label counter for loops, ifs, methods, etc.
label_count = 0
def new_label():
    global label_count
    name = f"L{label_count}"
    label_count += 1
    return name