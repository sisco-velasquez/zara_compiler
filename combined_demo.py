#!/usr/bin/env python3
"""
Combined Demo of Week 8 & 9
Shows optimization of object-oriented code
"""

import sys
import os

# Add week directories to path
sys.path.append('week8')
sys.path.append('week9')

from week8.optimizer import TACOptimizer
from week9.oo_compiler import OOCompiler, demo_oo_compiler


def combined_demo():
    """Show complete workflow from OO compilation to optimization"""
    print("=" * 80)
    print("🚀 ZARA COMPILER - WEEKS 8 & 9 COMBINED DEMO")
    print("=" * 80)

    # Example OO source code
    source_code = """
class Calculator {
    method compute(integer x, integer y) -> integer {
        integer result = 0;

        # Loop with invariant computation
        integer i = 0;
        do {
            # This computation is loop invariant
            integer constant_part = 100 * 50 + 20;

            # This depends on loop variable
            result = result + x * y;

            i = i + 1;
        } while (i < 10);

        return result;
    }
}

Calculator calc = new Calculator();
integer answer = calc.compute(5, 3);
print("Result: " + answer);
"""

    print("\n📝 SOURCE CODE:")
    print(source_code)

    # Step 1: Compile OO code to TAC
    print("\n" + "-" * 80)
    print("STEP 1: OBJECT-ORIENTED COMPILATION (Week 9)")
    print("-" * 80)

    oo_compiler = OOCompiler()
    tac_code = oo_compiler.compile(source_code)

    print("\nGenerated TAC before optimization:")
    for i, line in enumerate(tac_code):
        if line:
            print(f"{i:3d}: {line}")

    # Step 2: Optimize the TAC
    print("\n" + "-" * 80)
    print("STEP 2: CODE OPTIMIZATION (Week 8)")
    print("-" * 80)

    # Convert TAC to list format for optimizer
    tac_list = [line for line in tac_code if line.strip()]

    optimizer = TACOptimizer()
    optimized_tac = optimizer.optimize(tac_list)

    print("\n✅ OPTIMIZED TAC CODE:")
    for i, line in enumerate(optimized_tac):
        if line:
            print(f"{i:3d}: {line}")

    optimizer.print_stats()

    # Step 3: Show improvements
    print("\n" + "-" * 80)
    print("STEP 3: OPTIMIZATION ANALYSIS")
    print("-" * 80)

    original_size = len([l for l in tac_list if l.strip()])
    optimized_size = len([l for l in optimized_tac if l.strip()])

    print(f"Original TAC instructions: {original_size}")
    print(f"Optimized TAC instructions: {optimized_size}")
    print(f"Reduction: {original_size - optimized_size} instructions " +
          f"({((original_size - optimized_size) / original_size * 100):.1f}%)")

    print("\n🎯 OPTIMIZATIONS APPLIED:")
    print("1. Constant Folding: 100 * 50 + 20 → 5020")
    print("2. Loop Invariant Motion: Moved constant_part outside loop")
    print("3. Dead Code Elimination: Removed unreachable code (if any)")

    # Step 4: Additional examples
    print("\n" + "-" * 80)
    print("ADDITIONAL OPTIMIZATION EXAMPLES")
    print("-" * 80)

    # Example with more optimization opportunities
    test_tac = [
        "t0 = 5 + 3 * 2",  # → 11
        "x = t0",
        "t1 = 0 * x",  # → 0
        "y = t1",
        "if false goto Lskip",  # Dead code
        "t2 = 10",
        "z = t2",
        "Lskip:",
        "t3 = 0",
        "i = t3",
        "Lloop:",
        "t4 = 50 * 2",  # Loop invariant → 100
        "temp = t4",
        "t5 = i + 1",
        "i = t5",
        "if i < 10 goto Lloop"
    ]

    print("\nTest TAC for optimization:")
    for line in test_tac:
        print(f"  {line}")

    optimizer2 = TACOptimizer()
    result = optimizer2.optimize(test_tac)

    print("\nOptimized result:")
    for line in result:
        print(f"  {line}")

    print("\n" + "=" * 80)
    print("✅ DEMO COMPLETED SUCCESSFULLY")
    print("=" * 80)


def run_individual_demos():
    """Run individual week demos"""
    print("\nChoose which demo to run:")
    print("1. Week 8: Code Optimization Demo")
    print("2. Week 9: Object-Oriented Compiler Demo")
    print("3. Combined Demo (Weeks 8 & 9)")
    print("4. Run all demos")

    choice = input("\nEnter your choice (1-4): ").strip()

    if choice == '1':
        print("\nRunning Week 8 Demo...")
        # Import and run week8 demo
        from week8.optimizer import demo_optimizer
        demo_optimizer()

    elif choice == '2':
        print("\nRunning Week 9 Demo...")
        demo_oo_compiler()

    elif choice == '3':
        combined_demo()

    elif choice == '4':
        print("\n" + "=" * 80)
        print("RUNNING ALL DEMOS")
        print("=" * 80)

        print("\n📦 WEEK 8 DEMO:")
        from week8.optimizer import demo_optimizer
        demo_optimizer()

        print("\n" + "=" * 80)
        print("\n📦 WEEK 9 DEMO:")
        demo_oo_compiler()

        print("\n" + "=" * 80)
        print("\n📦 COMBINED DEMO:")
        combined_demo()

    else:
        print("Invalid choice. Running combined demo by default.")
        combined_demo()


if __name__ == "__main__":
    # Check if week modules exist
    if not os.path.exists('week8/optimizer.py') or not os.path.exists(
            'week9/oo_compiler.py'):
        print("⚠️  Please run this script from the project root directory.")
        print(
            "   Make sure week8/ and week9/ directories exist with the required files."
        )
        sys.exit(1)

    run_individual_demos()