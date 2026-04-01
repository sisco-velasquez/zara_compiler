#!/usr/bin/env python3
"""
Week 9: Object-Oriented Compiler Extension
Features:
1. Class declarations with inheritance
2. Methods with overloading
3. Object creation and method calls
4. Virtual method tables for polymorphism
"""


class OOCompiler:

    def __init__(self):
        self.class_table = {}
        self.symbol_table = {}
        self.tac_output = []
        self.current_class = None
        self.vtable = {}

        # Counters for generating unique names
        self.temp_counter = 0
        self.label_counter = 0
        self.object_counter = 0

    def compile(self, source_code):
        """Compile object-oriented Zara code to TAC"""
        print("\n" + "=" * 70)
        print("OBJECT-ORIENTED ZARA COMPILER")
        print("=" * 70)

        lines = source_code.strip().split('\n')
        line_num = 0

        for line in lines:
            line_num += 1
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            try:
                self._parse_line(line, line_num)
            except Exception as e:
                print(f"⚠️  Error at line {line_num}: {e}")
                print(f"   Line: {line}")

        return self.tac_output

    def _parse_line(self, line, line_num):
        """Parse a single line of Zara code"""
        # Class declaration
        if line.startswith('class '):
            self._parse_class_declaration(line)

        # Method declaration
        elif line.startswith('method '):
            self._parse_method_declaration(line)

        # Object creation
        elif 'new ' in line and '=' in line:
            self._parse_object_creation(line)

        # Method call
        elif '.' in line and '(' in line and ')' in line:
            self._parse_method_call(line)

        # Variable declaration
        elif any(
                line.startswith(t)
                for t in ['integer ', 'float ', 'string ', 'boolean ']):
            self._parse_variable_declaration(line)

        # Assignment
        elif '=' in line and not line.startswith(
                'if ') and not line.startswith('while '):
            self._parse_assignment(line)

        # Print statement
        elif line.startswith('print('):
            self._parse_print_statement(line)

    def _parse_class_declaration(self, line):
        """Parse class definition with optional inheritance"""
        parts = line.split()

        if len(parts) < 2:
            raise ValueError("Invalid class declaration")

        class_name = parts[1]
        parent_class = None

        # Check for inheritance
        if len(parts) > 3 and parts[2] == ':':
            parent_class = parts[3]

        self.current_class = class_name

        # Initialize class entry
        self.class_table[class_name] = {
            'parent': parent_class,
            'methods': {},
            'attributes': {},
            'vtable_offset': 0
        }

        # Initialize vtable
        self.vtable[class_name] = {}

        # Inherit from parent if exists
        if parent_class and parent_class in self.class_table:
            parent_methods = self.class_table[parent_class]['methods']
            self.class_table[class_name]['methods'].update(parent_methods)
            self.vtable[class_name].update(self.vtable[parent_class])

        print(f"📦 Defined class: {class_name}", end="")
        if parent_class:
            print(f" (inherits from {parent_class})")
        else:
            print()

        self.tac_output.append(f"# CLASS {class_name} DEFINITION")
        if parent_class:
            self.tac_output.append(f"# Parent: {parent_class}")

    def _parse_method_declaration(self, line):
        """Parse method with parameters and return type"""
        if not self.current_class:
            raise ValueError("Method defined outside class")

        # Extract method signature
        method_text = line[7:].split(
            '{')[0].strip()  # Remove 'method ' and body
        method_name = method_text.split('(')[0].strip()

        # Extract parameters
        params_text = method_text.split('(')[1].split(')')[0]
        params = [p.strip()
                  for p in params_text.split(',')] if params_text else []

        # Check for return type
        return_type = 'void'
        if '->' in line:
            return_type = line.split('->')[1].split()[0].strip()

        # Create method signature
        param_count = len(params)
        method_signature = f"{method_name}_{param_count}"

        # Generate method label
        method_label = f"M_{self.current_class}_{method_name}_{param_count}"

        # Store method
        self.class_table[self.current_class]['methods'][method_signature] = {
            'name': method_name,
            'label': method_label,
            'params': params,
            'return_type': return_type,
            'param_count': param_count
        }

        # Add to vtable
        vtable_index = len(self.vtable[self.current_class])
        self.vtable[self.current_class][method_name] = {
            'index': vtable_index,
            'label': method_label,
            'signature': method_signature
        }

        print(
            f"  📝 Method: {method_name}({', '.join(params)}) -> {return_type}")

        # Generate TAC for method
        self.tac_output.append(
            f"{method_label}:  # Method {method_name} entry")
        self.tac_output.append(f"    # Parameters: {params}")
        self.tac_output.append(f"    # Return type: {return_type}")

        # Generate parameter assignments
        for i, param in enumerate(params):
            self.tac_output.append(f"    {param} = param{i}")

        # Placeholder for method body
        self.tac_output.append(f"    # Method body would be generated here")

        if return_type != 'void':
            self.tac_output.append(f"    return result")
        else:
            self.tac_output.append(f"    return")

        self.tac_output.append(f"# End of method {method_name}\n")

    def _parse_object_creation(self, line):
        """Parse object instantiation"""
        # Format: Type obj = new Type(args)
        var_part = line.split('=')[0].strip()
        new_part = line.split('=')[1].strip()

        # Extract object name and type
        if ' ' in var_part:
            obj_type = var_part.split()[0]
            obj_name = var_part.split()[1]
        else:
            obj_name = var_part
            # Try to infer type from 'new' part
            obj_type = new_part.split('new')[1].split('(')[0].strip()

        # Extract constructor arguments
        args_text = new_part.split('(')[1].split(')')[0]
        args = [arg.strip()
                for arg in args_text.split(',')] if args_text else []

        # Validate class exists
        if obj_type not in self.class_table:
            raise ValueError(f"Class '{obj_type}' not defined")

        # Generate unique object ID
        obj_id = f"obj_{self.object_counter}"
        self.object_counter += 1

        # Store in symbol table
        self.symbol_table[obj_name] = {
            'type': 'object',
            'class': obj_type,
            'id': obj_id,
            'vtable_ptr': f"vtable_{obj_type}"
        }

        print(f"  🆕 Created object: {obj_name} ({obj_id}) of type {obj_type}")

        # Generate TAC for object creation
        self.tac_output.append(f"# Object creation: {obj_name}")
        self.tac_output.append(
            f"t{self.temp_counter} = allocate(sizeof({obj_type}))")
        self.temp_counter += 1
        self.tac_output.append(f"{obj_name} = t{self.temp_counter-1}")
        self.tac_output.append(f"{obj_name}_vtable = &{obj_type}_vtable")

        # Call constructor if arguments provided
        if args:
            self.tac_output.append(
                f"# Constructor call with {len(args)} arguments")
            for i, arg in enumerate(args):
                self.tac_output.append(f"  param{i} = {arg}")
            self.tac_output.append(f"  call {obj_type}_constructor")

        self.tac_output.append("")

    def _parse_method_call(self, line):
        """Parse method call with dynamic dispatch"""
        # Format: obj.method(args)
        obj_name = line.split('.')[0].strip()
        rest = line.split('.')[1]
        method_name = rest.split('(')[0].strip()

        # Extract arguments
        args_text = rest.split('(')[1].split(')')[0]
        args = [arg.strip()
                for arg in args_text.split(',')] if args_text else []

        # Validate object exists
        if obj_name not in self.symbol_table:
            raise ValueError(f"Object '{obj_name}' not found")

        obj_info = self.symbol_table[obj_name]
        obj_class = obj_info['class']

        print(f"  📞 Method call: {obj_name}.{method_name}({', '.join(args)})")

        # Generate TAC for method call
        self.tac_output.append(f"# Method call: {obj_name}.{method_name}")

        # Pass arguments
        for i, arg in enumerate(args):
            self.tac_output.append(f"  param{i} = {arg}")

        # Dynamic dispatch through vtable
        self.tac_output.append(f"  # Dynamic dispatch for {method_name}")

        # Find method in class hierarchy
        method_info = self._resolve_method(obj_class, method_name, len(args))

        if method_info:
            # Direct call if method found
            self.tac_output.append(f"  call {method_info['label']}")

            # Store return value if needed
            if method_info['return_type'] != 'void':
                self.tac_output.append(
                    f"  t{self.temp_counter} = return_value")
                self.temp_counter += 1
        else:
            # Virtual dispatch through vtable
            self.tac_output.append(
                f"  t{self.temp_counter} = {obj_name}_vtable[{method_name}_index]"
            )
            self.temp_counter += 1
            self.tac_output.append(f"  call_indirect t{self.temp_counter-1}")

        self.tac_output.append("")

    def _resolve_method(self, class_name, method_name, arg_count):
        """Resolve method in class hierarchy"""
        current = class_name

        while current:
            # Check for exact signature match
            signature = f"{method_name}_{arg_count}"
            if (current in self.class_table
                    and signature in self.class_table[current]['methods']):
                return self.class_table[current]['methods'][signature]

            # Move to parent class
            if (current in self.class_table
                    and self.class_table[current]['parent']):
                current = self.class_table[current]['parent']
            else:
                break

        return None

    def _parse_variable_declaration(self, line):
        """Parse variable declaration"""
        parts = line.split()
        var_type = parts[0]
        var_decl = parts[1].rstrip(';')

        # Check for initialization
        if '=' in var_decl:
            var_name, value = var_decl.split('=')
            var_name = var_name.strip()
            value = value.strip()
        else:
            var_name = var_decl
            value = None

        # Store in appropriate table
        if self.current_class:
            # Class attribute
            self.class_table[self.current_class]['attributes'][var_name] = {
                'type':
                var_type,
                'value':
                value,
                'offset':
                len(self.class_table[self.current_class]['attributes']) * 4
            }
            print(f"  📍 Class attribute: {var_name} : {var_type}")
        else:
            # Global variable
            self.symbol_table[var_name] = {'type': var_type, 'value': value}
            print(f"  📍 Global variable: {var_name} : {var_type}")

        # Generate TAC
        if value:
            self.tac_output.append(f"{var_name} = {value}")
        else:
            self.tac_output.append(f"{var_name} = undefined_{var_type}")

    def _parse_assignment(self, line):
        """Parse assignment statement"""
        lhs, rhs = line.split('=')
        lhs = lhs.strip()
        rhs = rhs.strip().rstrip(';')

        self.tac_output.append(f"{lhs} = {rhs}")

    def _parse_print_statement(self, line):
        """Parse print statement"""
        # Extract expression inside print()
        start = line.find('(') + 1
        end = line.rfind(')')
        expr = line[start:end].strip()

        self.tac_output.append(f"print {expr}")

    def generate_vtables(self):
        """Generate virtual table initialization code"""
        print("\n" + "=" * 60)
        print("VIRTUAL METHOD TABLES")
        print("=" * 60)

        for class_name, methods in self.vtable.items():
            if methods:
                print(f"\nVTable for {class_name}:")
                self.tac_output.append(f"\n# VTABLE for {class_name}")
                self.tac_output.append(f"{class_name}_vtable:")

                for method_name, info in methods.items():
                    print(
                        f"  [{info['index']}] {method_name} → {info['label']}")
                    self.tac_output.append(
                        f"  .word {info['label']}  # {method_name}")

    def display_summary(self):
        """Display compilation summary"""
        print("\n" + "=" * 70)
        print("COMPILATION SUMMARY")
        print("=" * 70)

        print("\n📊 CLASS HIERARCHY:")
        for class_name, class_info in self.class_table.items():
            print(f"\n  Class: {class_name}")
            if class_info['parent']:
                print(f"    Parent: {class_info['parent']}")

            if class_info['attributes']:
                print(f"    Attributes ({len(class_info['attributes'])}):")
                for attr, info in class_info['attributes'].items():
                    value_str = f" = {info['value']}" if info['value'] else ""
                    print(f"      {attr} : {info['type']}{value_str}")

            if class_info['methods']:
                print(f"    Methods ({len(class_info['methods'])}):")
                for sig, method in class_info['methods'].items():
                    params_str = ', '.join(method['params'])
                    print(
                        f"      {method['name']}({params_str}) → {method['return_type']}"
                    )

        print("\n📊 SYMBOL TABLE:")
        if self.symbol_table:
            for name, info in self.symbol_table.items():
                if info['type'] == 'object':
                    print(
                        f"  {name}: object of {info['class']} [{info['id']}]")
                else:
                    value_str = f" = {info['value']}" if 'value' in info else ""
                    print(f"  {name}: {info['type']}{value_str}")
        else:
            print("  (No global symbols)")

        print("\n📊 GENERATED TAC:")
        for i, line in enumerate(self.tac_output):
            print(f"{i:3d}: {line}")


def demo_oo_compiler():
    """Demonstrate the OO compiler"""
    # Example OO Zara program
    source_code = """
# Simple class hierarchy demonstrating OO features
class Animal {
    string name;
    integer age;

    method makeSound() {
        print("Generic animal sound");
    }

    method eat(string food) {
        print(name + " eats " + food);
    }

    method getAge() -> integer {
        return age;
    }
}

class Dog : Animal {
    string breed;

    method makeSound() {
        print("Woof! Woof!");
    }

    method fetch(string item) {
        print(name + " fetches " + item);
    }
}

class Cat : Animal {
    method makeSound() {
        print("Meow!");
    }

    method purr() {
        print(name + " purrs...");
    }
}

# Create objects
Dog myDog = new Dog();
myDog.name = "Buddy";
myDog.age = 3;
myDog.breed = "Golden Retriever";

Cat myCat = new Cat();
myCat.name = "Whiskers";
myCat.age = 2;

# Method calls
myDog.makeSound();
myDog.eat("bone");
myDog.fetch("ball");

myCat.makeSound();
myCat.eat("fish");
myCat.purr();

# Demonstrate polymorphism
Animal animal1 = myDog;
Animal animal2 = myCat;

print("Polymorphic calls:");
animal1.makeSound();
animal2.makeSound();
"""

    compiler = OOCompiler()
    compiler.compile(source_code)
    compiler.generate_vtables()
    compiler.display_summary()


if __name__ == "__main__":
    demo_oo_compiler()