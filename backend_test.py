import requests
import sys
import base64
from datetime import datetime

class QuizIQAPITester:
    def __init__(self, base_url="https://quiziq-panel.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.admin_username = "admin"
        self.admin_password = "ba7a7m1ZX3"

    def run_test(self, name, method, endpoint, expected_status, data=None, auth=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if auth:
            # Basic Auth
            credentials = base64.b64encode(f"{auth[0]}:{auth[1]}".encode()).decode()
            headers['Authorization'] = f'Basic {credentials}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {response_data}")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test(
            "Root API Endpoint",
            "GET",
            "api/",
            200
        )

    def test_admin_login_valid(self):
        """Test admin login with valid credentials"""
        return self.run_test(
            "Admin Login (Valid Credentials)",
            "POST",
            "api/admin/login",
            200,
            data={"username": self.admin_username, "password": self.admin_password}
        )

    def test_admin_login_invalid(self):
        """Test admin login with invalid credentials"""
        return self.run_test(
            "Admin Login (Invalid Credentials)",
            "POST",
            "api/admin/login",
            401,
            data={"username": "wrong", "password": "wrong"}
        )

    def test_get_questions_with_auth(self):
        """Test getting questions with valid auth"""
        return self.run_test(
            "Get Questions (With Auth)",
            "GET",
            "api/admin/questions",
            200,
            auth=(self.admin_username, self.admin_password)
        )

    def test_get_questions_without_auth(self):
        """Test getting questions without auth"""
        return self.run_test(
            "Get Questions (Without Auth)",
            "GET",
            "api/admin/questions",
            401
        )

    def test_get_stats_with_auth(self):
        """Test getting stats with valid auth"""
        return self.run_test(
            "Get Stats (With Auth)",
            "GET",
            "api/admin/stats",
            200,
            auth=(self.admin_username, self.admin_password)
        )

    def test_get_stats_without_auth(self):
        """Test getting stats without auth"""
        return self.run_test(
            "Get Stats (Without Auth)",
            "GET",
            "api/admin/stats",
            401
        )

    def test_create_question(self):
        """Test creating a new question"""
        test_question = {
            "first_name": "Test",
            "last_name": "User",
            "email": "test@example.com",
            "phone": "+1234567890",
            "region": "Test Region",
            "category": "Test Category",
            "question": "What is 2+2?",
            "answer_a": "3",
            "answer_b": "4",
            "answer_c": "5",
            "answer_d": "6",
            "correct_answer": "B"
        }
        
        return self.run_test(
            "Create Question",
            "POST",
            "api/admin/questions",
            200,
            data=test_question,
            auth=(self.admin_username, self.admin_password)
        )

def main():
    print("🚀 Starting QuizIQ Admin Panel API Tests")
    print("=" * 50)
    
    tester = QuizIQAPITester()
    
    # Test sequence
    tests = [
        tester.test_root_endpoint,
        tester.test_admin_login_valid,
        tester.test_admin_login_invalid,
        tester.test_get_questions_without_auth,
        tester.test_get_questions_with_auth,
        tester.test_get_stats_without_auth,
        tester.test_get_stats_with_auth,
        tester.test_create_question
    ]
    
    # Run all tests
    for test in tests:
        test()
    
    # Print final results
    print("\n" + "=" * 50)
    print(f"📊 Final Results: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed!")
        return 1

if __name__ == "__main__":
    sys.exit(main())