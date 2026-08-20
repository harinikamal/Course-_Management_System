import unittest
import sys
from test_app import CourseManagementSystemTests

if __name__ == '__main__':
    suite = unittest.TestLoader().loadTestsFromTestCase(CourseManagementSystemTests)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n--- Failure Details ---")
    for failure in result.failures:
        print(f"Test case: {failure[0]}")
        print(f"Traceback:\n{failure[1]}")
        print("="*60)
        
    for error in result.errors:
        print(f"Error in test: {error[0]}")
        print(f"Traceback:\n{error[1]}")
        print("="*60)
        
    sys.exit(len(result.failures) + len(result.errors))
