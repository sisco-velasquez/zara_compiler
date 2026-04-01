#!/bin/bash
# Zara Compiler Project - Run Script
# Usage: ./run_all.sh [week8|week9|combined|all]

set -e  # Exit on error

echo "========================================"
echo "Zara Compiler Project - Execution Script"
echo "========================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_color() {
    echo -e "${2}${1}${NC}"
}

# Function to run Week 8 demo
run_week8() {
    print_color "Running Week 8: Code Optimization Demo..." "$BLUE"
    echo "----------------------------------------"
    cd week8
    python3 optimizer.py
    cd ..
    echo ""
}

# Function to run Week 9 demo
run_week9() {
    print_color "Running Week 9: Object-Oriented Compiler Demo..." "$BLUE"
    echo "----------------------------------------"
    cd week9
    python3 oo_compiler.py
    cd ..
    echo ""
}

# Function to run combined demo
run_combined() {
    print_color "Running Combined Demo (Weeks 8 & 9)..." "$GREEN"
    echo "----------------------------------------"
    python3 combined_demo.py
    echo ""
}

# Function to run tests
run_tests() {
    print_color "Running tests..." "$YELLOW"
    echo "----------------------------------------"

    # Test Week 8
    if [ -f "week8/test_optimizer.py" ]; then
        print_color "Testing Week 8 Optimizer..." "$BLUE"
        cd week8
        python3 -m pytest test_optimizer.py -v || true
        cd ..
    else
        print_color "Week 8 tests not found, creating test file..." "$YELLOW"
        cat > week8/test_optimizer.py << 'EOF'
#!/usr/bin/env python3
"""Tests for Week 8 Optimizer"""
import unittest
from optimizer import TACOptimizer

class TestOptimizer(unittest.TestCase):
    def test_constant_folding(self):
        optimizer = TACOptimizer()
        tac = ["t0 = 5 + 3 * 2", "x = t0"]
        result = optimizer.constant_folding(tac)
        self.assertIn("t0 = 11", result)

    def test_dead_code_elimination(self):
        optimizer = TACOptimizer()
        tac = ["if false goto L1", "x = 10", "L1:"]
        result = optimizer.dead_code_elimination(tac)
        self.assertNotIn("x = 10", result)

if __name__ == '__main__':
    unittest.main()
EOF
        cd week8
        python3 test_optimizer.py
        cd ..
    fi

    # Test Week 9
    if [ -f "week9/test_oo_compiler.py" ]; then
        print_color "Testing Week 9 OO Compiler..." "$BLUE"
        cd week9
        python3 -m pytest test_oo_compiler.py -v || true
        cd ..
    else
        print_color "Week 9 tests not found, creating test file..." "$YELLOW"
        cat > week9/test_oo_compiler.py << 'EOF'
#!/usr/bin/env python3
"""Tests for Week 9 OO Compiler"""
import unittest
from oo_compiler import OOCompiler

class TestOOCompiler(unittest.TestCase):
    def test_class_parsing(self):
        compiler = OOCompiler()
        compiler._parse_class_declaration("class Animal")
        self.assertIn("Animal", compiler.class_table)

    def test_method_parsing(self):
        compiler = OOCompiler()
        compiler.current_class = "Test"
        compiler._parse_method_declaration("method foo() { }")
        self.assertTrue(any("foo" in key for key in compiler.class_table["Test"]["methods"]))

if __name__ == '__main__':
    unittest.main()
EOF
        cd week9
        python3 test_oo_compiler.py
        cd ..
    fi
}

# Function to clean up
clean() {
    print_color "Cleaning up generated files..." "$YELLOW"
    find . -name "*.pyc" -delete
    find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
    rm -rf outputs/*
    print_color "Cleanup complete!" "$GREEN"
}

# Function to show help
show_help() {
    echo "Usage: $0 [OPTION]"
    echo ""
    echo "Options:"
    echo "  week8      Run Week 8: Code Optimization demo"
    echo "  week9      Run Week 9: Object-Oriented Compiler demo"
    echo "  combined   Run combined demo (Weeks 8 & 9)"
    echo "  all        Run all demos sequentially"
    echo "  test       Run tests"
    echo "  clean      Clean generated files"
    echo "  help       Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 week8        # Run only Week 8 demo"
    echo "  $0 all          # Run all demos"
    echo "  $0 test         # Run tests"
    echo ""
}

# Main execution
case "${1:-help}" in
    "week8")
        run_week8
        ;;
    "week9")
        run_week9
        ;;
    "combined")
        run_combined
        ;;
    "all")
        print_color "Running all demos..." "$GREEN"
        echo "========================================"
        run_week8
        run_week9
        run_combined
        print_color "All demos completed successfully!" "$GREEN"
        ;;
    "test")
        run_tests
        ;;
    "clean")
        clean
        ;;
    "help"|"-h"|"--help")
        show_help
        ;;
    *)
        print_color "Invalid option: $1" "$RED"
        show_help
        exit 1
        ;;
esac

print_color "========================================" "$BLUE"
print_color "Script execution completed!" "$GREEN"