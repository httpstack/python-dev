#!/usr/bin/python3
"""
Framework Diagnostics Script
Run this to check if your framework is set up correctly
"""

import os
import sys
from pathlib import Path

def check_file(path, description, should_be_executable=False):
    """Check if a file exists and has correct permissions"""
    p = Path(path)
    
    if not p.exists():
        print(f"❌ {description}: NOT FOUND")
        print(f"   Expected: {path}")
        return False
    
    if should_be_executable and not os.access(path, os.X_OK):
        print(f"⚠️  {description}: Found but NOT EXECUTABLE")
        print(f"   Fix: chmod +x {path}")
        return False
    
    print(f"✅ {description}: OK")
    return True

def check_module(module_name, attr=None):
    """Check if a module can be imported and has expected attributes"""
    try:
        mod = __import__(module_name, fromlist=[attr] if attr else [])
        if attr and not hasattr(mod, attr):
            print(f"❌ {module_name}.{attr}: MISSING ATTRIBUTE")
            return False
        print(f"✅ {module_name}: OK")
        return True
    except ImportError as e:
        print(f"❌ {module_name}: IMPORT ERROR")
        print(f"   {e}")
        return False

def check_class_method(module_name, class_name, method_name):
    """Check if a class has a specific method"""
    try:
        mod = __import__(module_name, fromlist=[class_name])
        cls = getattr(mod, class_name)
        if not hasattr(cls, method_name):
            print(f"❌ {class_name}.{method_name}: METHOD NOT FOUND")
            return False
        print(f"✅ {class_name}.{method_name}: OK")
        return True
    except Exception as e:
        print(f"❌ {class_name}.{method_name}: ERROR")
        print(f"   {e}")
        return False

def main():
    print("=" * 60)
    print("FRAMEWORK DIAGNOSTICS")
    print("=" * 60)
    
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Add to Python path
    sys.path.insert(0, str(script_dir.parent))
    
    print("\n1. CHECKING FILE STRUCTURE")
    print("-" * 60)
    
    files = [
        ("index.py", "Entry point", True),
        (".htaccess", ".htaccess file", False),
        ("app/App.py", "App class", False),
        ("app/services/base.py", "BaseServices", False),
        ("base/di/Container.py", "Container", False),
        ("base/routing/Router.py", "Router", False),
        ("base/routing/Route.py", "Route", False),
        ("base/http/Request.py", "Request", False),
        ("base/http/Response.py", "Response", False),
    ]
    
    file_checks = []
    for path, desc, executable in files:
        file_checks.append(check_file(path, desc, executable))
    
    print("\n2. CHECKING PYTHON IMPORTS")
    print("-" * 60)
    
    import_checks = []
    
    # Basic imports
    import_checks.append(check_module("app.App", "App"))
    import_checks.append(check_module("base.di.Container", "Container"))
    import_checks.append(check_module("base.routing.Router", "Router"))
    import_checks.append(check_module("base.routing.Route", "Route"))
    import_checks.append(check_module("base.http.Request", "Request"))
    import_checks.append(check_module("base.http.Response", "Response"))
    
    print("\n3. CHECKING ROUTE CLASS")
    print("-" * 60)
    
    route_checks = []
    route_checks.append(check_class_method("base.routing.Route", "Route", "matches"))
    route_checks.append(check_class_method("base.routing.Route", "Route", "_compile_pattern"))
    route_checks.append(check_class_method("base.routing.Route", "Route", "_extract_params"))
    
    print("\n4. CHECKING ROUTER CLASS")
    print("-" * 60)
    
    router_checks = []
    router_checks.append(check_class_method("base.routing.Router", "Router", "add_route"))
    router_checks.append(check_class_method("base.routing.Router", "Router", "find_route"))
    router_checks.append(check_class_method("base.routing.Router", "Router", "dispatch"))
    router_checks.append(check_class_method("base.routing.Router", "Router", "register_middleware"))
    
    print("\n5. CHECKING CONTAINER CLASS")
    print("-" * 60)
    
    container_checks = []
    container_checks.append(check_class_method("base.di.Container", "Container", "make"))
    container_checks.append(check_class_method("base.di.Container", "Container", "singleton"))
    container_checks.append(check_class_method("base.di.Container", "Container", "factory"))
    
    print("\n6. CHECKING RESPONSE CLASS")
    print("-" * 60)
    
    response_checks = []
    response_checks.append(check_class_method("base.http.Response", "Response", "send"))
    response_checks.append(check_class_method("base.http.Response", "Response", "set_status_code"))
    response_checks.append(check_class_method("base.http.Response", "Response", "set_body"))
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    total_checks = (
        len(file_checks) + 
        len(import_checks) + 
        len(route_checks) + 
        len(router_checks) + 
        len(container_checks) +
        len(response_checks)
    )
    
    passed_checks = (
        sum(file_checks) + 
        sum(import_checks) + 
        sum(route_checks) + 
        sum(router_checks) + 
        sum(container_checks) +
        sum(response_checks)
    )
    
    print(f"\nPassed: {passed_checks}/{total_checks}")
    
    if passed_checks == total_checks:
        print("\n🎉 ALL CHECKS PASSED! Your framework is set up correctly.")
    else:
        print(f"\n⚠️  {total_checks - passed_checks} checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("1. Missing Route.matches: cp Route.py base/routing/Route.py")
        print("2. File not executable: chmod +x index.py")
        print("3. Missing files: Copy all required files from outputs/")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
