"""
Quick test validator - checks test structure without running full suite.
This script validates that all test files are properly structured.
"""

import ast
import sys
from pathlib import Path


def validate_test_file(file_path: Path) -> dict:
    """Validate a single test file."""
    result = {
        "file": file_path.name,
        "classes": [],
        "functions": [],
        "test_count": 0,
        "errors": [],
    }
    
    try:
        with open(file_path, "r") as f:
            tree = ast.parse(f.read(), filename=str(file_path))
        
        # Find all classes and their methods
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
                result["classes"].append(node.name)
                # Count test methods in class (including decorated ones)
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        if item.name.startswith("test_"):
                            result["test_count"] += 1
            
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith("test_"):
                    result["functions"].append(node.name)
                    result["test_count"] += 1
    
    except SyntaxError as e:
        result["errors"].append(f"Syntax error: {e}")
    except Exception as e:
        result["errors"].append(f"Error: {e}")
    
    return result


def main():
    """Validate all test files."""
    project_root = Path(__file__).parent
    tests_dir = project_root / "tests"
    
    if not tests_dir.exists():
        print(f"❌ Tests directory not found: {tests_dir}")
        sys.exit(1)
    
    print("🔍 LuminaLib Test Structure Validator")
    print("=" * 60)
    print()
    
    # Find all test files
    test_files = list(tests_dir.rglob("test_*.py"))
    
    if not test_files:
        print("❌ No test files found!")
        sys.exit(1)
    
    print(f"📁 Found {len(test_files)} test file(s)")
    print()
    
    total_tests = 0
    total_errors = 0
    
    for test_file in sorted(test_files):
        rel_path = test_file.relative_to(project_root)
        result = validate_test_file(test_file)
        
        print(f"📄 {rel_path}")
        
        if result["errors"]:
            print(f"   ❌ Errors found:")
            for error in result["errors"]:
                print(f"      - {error}")
            total_errors += len(result["errors"])
        else:
            print(f"   ✅ Valid syntax")
        
        if result["classes"]:
            print(f"   📦 Test Classes: {', '.join(result['classes'])}")
        
        if result["test_count"] > 0:
            print(f"   🧪 Test Count: {result['test_count']}")
            total_tests += result["test_count"]
        else:
            print(f"   ⚠️  No tests found in this file")
        
        print()
    
    print("=" * 60)
    print()
    
    if total_errors > 0:
        print(f"❌ Validation failed with {total_errors} error(s)")
        sys.exit(1)
    else:
        print(f"✅ All test files are syntactically valid!")
        print(f"✅ Total test count: {total_tests}")
        print()
        print("📋 Test files discovered:")
        for test_file in sorted(test_files):
            print(f"   • {test_file.relative_to(project_root)}")
        
        print()
        print("🚀 To run the tests:")
        print("   Option 1 (Docker):  docker-compose run --rm api pytest tests/ -v")
        print("   Option 2 (Local):   ./run_tests.sh")
        print("   Option 3 (Direct):  python3 -m pytest tests/ -v")
        
        sys.exit(0)


if __name__ == "__main__":
    main()
