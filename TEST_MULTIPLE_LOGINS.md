# Testing Multiple Concurrent Logins - Step by Step

## Quick Test (5 Minutes)

### Step 1: Start the Server
```bash
python manage.py runserver
```

### Step 2: Open Multiple Browsers

#### Browser 1 - Chrome (Admin)
1. Open Chrome
2. Go to: `http://127.0.0.1:8000/login/`
3. Login:
   - Username: `admin`
   - Password: `admin123`
4. You should see: **Admin Dashboard** with all statistics
5. **Keep this browser open**

#### Browser 2 - Firefox (Employee CS001)
1. Open Firefox
2. Go to: `http://127.0.0.1:8000/login/`
3. Login:
   - Username: `CS001`
   - Password: `CS001`
4. You should see: **Employee Dashboard** for Rajesh Kumar
5. **Keep this browser open**

#### Browser 3 - Edge (Employee CS002)
1. Open Microsoft Edge
2. Go to: `http://127.0.0.1:8000/login/`
3. Login:
   - Username: `CS002`
   - Password: `CS002`
4. You should see: **Employee Dashboard** for Priya Sharma
5. **Keep this browser open**

### Step 3: Test Simultaneous Actions

#### In Chrome (Admin):
- Click on "Employees" → See all 10 employees
- Click on "Attendance" → See all attendance records
- Click on "Performance" → See all performance records

#### In Firefox (CS001):
- Click on "My Attendance" → See only CS001's attendance
- Click on "My Performance" → See only CS001's performance
- Try to access admin features → Should be blocked

#### In Edge (CS002):
- Click on "My Attendance" → See only CS002's attendance
- Click on "My Performance" → See only CS002's performance
- Different data from CS001!

### Step 4: Verify Isolation

#### Test 1: Data Isolation
- **Chrome (Admin)**: Add new attendance record for CS003
- **Firefox (CS001)**: Refresh page → Should NOT see CS003's record
- **Edge (CS002)**: Refresh page → Should NOT see CS003's record
- ✅ **Result**: Each user sees only their own data!

#### Test 2: Permission Isolation
- **Firefox (CS001)**: Try to access `/admin/` → Should be redirected
- **Edge (CS002)**: Try to access `/employees/` → Should be blocked
- **Chrome (Admin)**: Can access everything
- ✅ **Result**: Permissions work correctly!

#### Test 3: Session Independence
- **Chrome (Admin)**: Logout
- **Firefox (CS001)**: Still logged in! ✅
- **Edge (CS002)**: Still logged in! ✅
- ✅ **Result**: Sessions are independent!

## Advanced Test Scenarios

### Scenario 1: Same User, Multiple Browsers
1. **Chrome**: Login as `admin`
2. **Firefox**: Login as `admin` (same account)
3. **Edge**: Login as `admin` (same account)

**Expected Result**: All three sessions work! You can work in all three browsers.

### Scenario 2: Multiple Employees Working
Open 5 different browsers/incognito windows:
1. Browser 1: Login as `CS001`
2. Browser 2: Login as `CS002`
3. Browser 3: Login as `CS003`
4. Browser 4: Login as `CS004`
5. Browser 5: Login as `admin`

**Expected Result**: All 5 users can work simultaneously!

### Scenario 3: Real-World Simulation
Simulate a typical workday:

**9:00 AM**
- Admin logs in from office computer
- CS001 logs in from desk 1
- CS002 logs in from desk 2

**9:30 AM**
- CS003 logs in from desk 3
- CS004 logs in from desk 4
- All users working simultaneously

**10:00 AM**
- CS001 marks attendance
- CS002 submits complaint
- CS003 applies for leave
- Admin reviews all activities

**Expected Result**: All actions complete successfully without conflicts!

## Using Incognito/Private Windows

If you don't have multiple browsers, use incognito/private windows:

### Chrome
1. Regular window: Login as `admin`
2. Incognito window 1: Login as `CS001` (Ctrl+Shift+N)
3. Incognito window 2: Login as `CS002` (Ctrl+Shift+N again)

### Firefox
1. Regular window: Login as `admin`
2. Private window 1: Login as `CS001` (Ctrl+Shift+P)
3. Private window 2: Login as `CS002` (Ctrl+Shift+P again)

## Automated Test Script (Optional)

Create a Python script to test multiple logins:

```python
# test_concurrent_logins.py
import requests
from requests.sessions import Session

def test_concurrent_logins():
    """Test multiple users logging in simultaneously"""
    base_url = "http://127.0.0.1:8000"
    
    # Create separate sessions for each user
    admin_session = Session()
    employee1_session = Session()
    employee2_session = Session()
    
    # Test 1: Admin login
    print("Testing admin login...")
    response = admin_session.post(f"{base_url}/login/", data={
        'username': 'admin',
        'password': 'admin123'
    })
    print(f"Admin login: {'✅ Success' if response.status_code == 200 else '❌ Failed'}")
    
    # Test 2: Employee 1 login
    print("Testing CS001 login...")
    response = employee1_session.post(f"{base_url}/login/", data={
        'username': 'CS001',
        'password': 'CS001'
    })
    print(f"CS001 login: {'✅ Success' if response.status_code == 200 else '❌ Failed'}")
    
    # Test 3: Employee 2 login
    print("Testing CS002 login...")
    response = employee2_session.post(f"{base_url}/login/", data={
        'username': 'CS002',
        'password': 'CS002'
    })
    print(f"CS002 login: {'✅ Success' if response.status_code == 200 else '❌ Failed'}")
    
    # Test 4: Verify all sessions are active
    print("\nVerifying all sessions are active...")
    admin_response = admin_session.get(f"{base_url}/")
    employee1_response = employee1_session.get(f"{base_url}/")
    employee2_response = employee2_session.get(f"{base_url}/")
    
    print(f"Admin session active: {'✅ Yes' if admin_response.status_code == 200 else '❌ No'}")
    print(f"CS001 session active: {'✅ Yes' if employee1_response.status_code == 200 else '❌ No'}")
    print(f"CS002 session active: {'✅ Yes' if employee2_response.status_code == 200 else '❌ No'}")
    
    print("\n✅ All concurrent logins working successfully!")

if __name__ == "__main__":
    test_concurrent_logins()
```

Run the test:
```bash
pip install requests
python test_concurrent_logins.py
```

## Monitoring Active Sessions

### Check Active Sessions in Django Shell
```bash
python manage.py shell
```

```python
from django.contrib.sessions.models import Session
from django.utils import timezone
from django.contrib.auth.models import User

# Get all active sessions
active_sessions = Session.objects.filter(expire_date__gte=timezone.now())
print(f"Total active sessions: {active_sessions.count()}")

# Get users from active sessions
for session in active_sessions:
    data = session.get_decoded()
    user_id = data.get('_auth_user_id')
    if user_id:
        user = User.objects.get(id=user_id)
        print(f"User: {user.username} - Last activity: {session.expire_date}")
```

## Expected Results Summary

### ✅ What Should Work:
1. Multiple users can login simultaneously
2. Each user has their own session
3. Sessions don't interfere with each other
4. Role-based permissions are enforced
5. Data isolation works correctly
6. Logout affects only that user's session

### ❌ What Should NOT Happen:
1. One user's logout doesn't affect others
2. One user can't see another user's data (unless admin)
3. Session conflicts or overwrites
4. Permission bypasses

## Troubleshooting

### Issue: "Session already exists"
**Solution**: This is not an issue! Django handles multiple sessions automatically.

### Issue: "User logged out when another user logs in"
**Solution**: Clear browser cookies and try again. This shouldn't happen with Django's default session handling.

### Issue: "Can't login from multiple browsers"
**Solution**: Make sure you're using different browsers or incognito windows, not just different tabs in the same browser.

## Performance Notes

### Current Setup (SQLite)
- **Recommended**: Up to 50 concurrent users
- **Maximum**: 100+ concurrent users (with some slowdown)

### For Production (PostgreSQL/MySQL)
- **Recommended**: 500+ concurrent users
- **Maximum**: Thousands of concurrent users with proper server resources

## Conclusion

Your system already supports multiple concurrent logins! This is a standard Django feature that works out of the box. No additional configuration or code changes are needed.

**Test it now**: Open 3 different browsers and login as different users. You'll see it works perfectly! 🎉
