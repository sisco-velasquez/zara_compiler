#!/usr/bin/env python3
"""
Week 8: Code Optimization
Three optimization techniques:
1. Constant Folding
2. Dead Code Elimination  
3. Loop Invariant Code Motion
"""


class TACOptimizer:

    def __init__(self):
        self.improvements = []
        self.stats = {
            'constant_folding': 0,
            'dead_code_removed': 0,
            'invariants_moved': 0
        }

    def optimize(self, tac_code):
        """Apply all optimization techniques in sequence"""
        print("\n🔧 Starting Optimization Process...")

        # Deep copy the input
        optimized = tac_code.copy()

        # Apply optimizations
        optimized = self.constant_folding(optimized)
        optimized = self.dead_code_elimination(optimized)
        optimized = self.loop_invariant_code_motion(optimized)

        return optimized

    def constant_folding(self, tac_code):
        """Evaluate constant expressions at compile time"""
        optimized = []
        constants = {}

        for line in tac_code:
            line = line.strip()
            if not line:
                optimized.append(line)
                continue

            if '=' in line:
                parts = line.split('=')
                lhs = parts[0].strip()
                rhs = parts[1].strip()

                # Check if RHS can be constant folded
                if self._is_constant_expression(rhs):
                    try:
                        # Safe evaluation
                        value = eval(rhs)
                        constants[lhs] = value
                        optimized.append(f"{lhs} = {value}")
                        self.improvements.append(
                            f"Constant folded: {rhs} → {value}")
                        self.stats['constant_folding'] += 1
                    except:
                        optimized.append(line)
                elif rhs in constants:
                    # Propagate constant
                    optimized.append(f"{lhs} = {constants[rhs]}")
                    self.improvements.append(
                        f"Constant propagated: {rhs} → {constants[rhs]}")
                    self.stats['constant_folding'] += 1
                else:
                    optimized.append(line)
            else:
                optimized.append(line)

        return optimized

    def _is_constant_expression(self, expr):
        """Check if expression contains only constants"""
        # Remove all whitespace
        expr = expr.replace(' ', '')

        # Check for simple constant
        if expr.isdigit() or (expr.startswith('-') and expr[1:].isdigit()):
            return True

        # Check for arithmetic with constants
        allowed_chars = set('0123456789+-*/(). ')
        if not all(c in allowed_chars for c in expr):
            return False

        # Try to evaluate safely
        try:
            # Replace potential variable names with 1 to test
            test_expr = expr
            for word in expr.split():
                if word.isalpha() and word not in ['true', 'false']:
                    return False
            eval(test_expr)
            return True
        except:
            return False

    def dead_code_elimination(self, tac_code):
        """Remove unreachable code"""
        optimized = []
        labels = {}

        # First pass: collect all labels and their positions
        for i, line in enumerate(tac_code):
            line = line.strip()
            if line.endswith(':') and line[0].isalpha() and line[0].isupper():
                label = line[:-1]
                labels[label] = i

        # Find reachable labels
        reachable = set()
        for line in tac_code:
            if 'goto' in line:
                parts = line.split('goto')
                if len(parts) > 1:
                    goto_label = parts[1].strip()
                    if goto_label in labels:
                        reachable.add(goto_label)

        # Start with L0 reachable
        if 'L0' in labels:
            reachable.add('L0')

        # Build optimized code
        current_label = None
        for line in tac_code:
            line = line.strip()
            if not line:
                optimized.append(line)
                continue

            # Check if this line is a label
            if line.endswith(':') and line[0].isalpha() and line[0].isupper():
                current_label = line[:-1]

            # Keep code if it's reachable
            if current_label is None or current_label in reachable:
                optimized.append(line)
            else:
                self.improvements.append(f"Dead code removed: {line}")
                self.stats['dead_code_removed'] += 1

        return optimized

    def loop_invariant_code_motion(self, tac_code):
        """Move computations outside loops"""
        optimized = []
        in_loop = False
        loop_start_idx = -1
        loop_body = []

        for i, line in enumerate(tac_code):
            line = line.strip()

            # Detect loop start
            if 'do-while start' in line or 'loop start' in line:
                in_loop = True
                loop_start_idx = len(optimized)
                loop_body = []
                optimized.append(line)
            # Detect loop end
            elif 'do-while end' in line or 'loop end' in line:
                in_loop = False
                # Move invariants before loop
                invariants = self._find_invariants(loop_body)
                for inv in invariants:
                    optimized.insert(loop_start_idx, inv)
                    self.improvements.append(f"Loop invariant moved: {inv}")
                    self.stats['invariants_moved'] += 1
                optimized.append(line)
            elif in_loop:
                loop_body.append(line)
                optimized.append(line)
            else:
                optimized.append(line)

        return optimized

    def _find_invariants(self, loop_body):
        """Find computations that don't change in loop"""
        invariants = []
        modified_vars = set()

        # Find variables modified in the loop
        for line in loop_body:
            if '=' in line:
                lhs = line.split('=')[0].strip()
                # Skip temporary variables
                if not lhs.startswith('t') and not lhs.startswith('L'):
                    modified_vars.add(lhs)

        # Find assignments that don't depend on modified variables
        for line in loop_body:
            if '=' in line:
                parts = line.split('=')
                lhs = parts[0].strip()
                rhs = parts[1].strip()

                # Check if RHS depends on modified variables
                is_invariant = True
                for var in modified_vars:
                    if var in rhs:
                        is_invariant = False
                        break

                # Temporary variables with constant RHS are invariants
                if is_invariant and lhs.startswith('t'):
                    invariants.append(line)

        return invariants

    def print_stats(self):
        """Print optimization statistics"""
        print("\n" + "=" * 60)
        print("OPTIMIZATION STATISTICS")
        print("=" * 60)
        print(f"Constant Folding Applied: {self.stats['constant_folding']}")
        print(
            f"Dead Code Instructions Removed: {self.stats['dead_code_removed']}"
        )
        print(f"Loop Invariants Moved: {self.stats['invariants_moved']}")
        print(f"Total Improvements: {len(self.improvements)}")

        if self.improvements:
            print("\nDetailed Improvements:")
            for i, imp in enumerate(self.improvements, 1):
                print(f"  {i}. {imp}")


def demo_optimizer():
    """Demonstrate the optimizer"""
    # Example TAC code from Week 7
    example_tac = [
        "# Original TAC from Week 7",
        "t0 = 10",
        "x = t0",
        "",
        "L0:  # method myFunc entry",
        "t1 = 20",
        "x = t1",
        "# End of method myFunc",
        "",
        "if x > 5 goto L1",
        "t2 = 5",
        "x = t2",
        "L1:  # If block end",
        "",
        "L2:  # do-while start",
        "t3 = 5 * 10 + 2",  # Should be folded to 52
        "invariant = t3",
        "t4 = 100",
        "x = t4",
        "if x > 0 goto L2",
        "L3:  # do-while end",
        "",
        "t5 = 0 * 100",  # Should be folded to 0
        "dead = t5"
    ]

    print("=" * 70)
    print("WEEK 8: CODE OPTIMIZATION DEMONSTRATION")
    print("=" * 70)

    print("\n📋 ORIGINAL THREE-ADDRESS CODE:")
    for i, line in enumerate(example_tac):
        if line:
            print(f"{i:3d}: {line}")

    optimizer = TACOptimizer()
    optimized = optimizer.optimize(example_tac)

    print("\n✅ OPTIMIZED THREE-ADDRESS CODE:")
    for i, line in enumerate(optimized):
        if line:
            print(f"{i:3d}: {line}")

    optimizer.print_stats()


if __name__ == "__main__":
    demo_optimizer()