# Database Access Guide

## Database Information
- **Database Type**: H2 In-Memory Database
- **JDBC URL**: `jdbc:h2:mem:authdb`
- **Username**: `sa`
- **Password**: (empty)
- **Table Name**: `users`

## Access Methods

### Method 1: H2 Console (Web Interface)

1. **Start your application** (it should already be running)

2. **Access H2 Console in Browser**:
   - URL: `http://localhost:8080/h2-console`

3. **Login Details**:
   - **JDBC URL**: `jdbc:h2:mem:authdb`
   - **User Name**: `sa`
   - **Password**: (leave empty)
   - Click **Connect**

4. **Query Users Table**:
   ```sql
   SELECT * FROM users;
   ```

   Or view table structure:
   ```sql
   SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'USERS';
   ```

   View table columns:
   ```sql
   SELECT * FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'USERS';
   ```

### Method 2: API Endpoint (View All Users)

**Get all users via API** (requires authentication):

```bash
# First, login to get a token
TOKEN=$(curl -s -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"your_username","password":"your_password"}' \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['token'])")

# Then get all users
curl -X GET http://localhost:8080/api/users/all \
  -H "Authorization: Bearer $TOKEN"
```

Or in Postman:
- **Method**: GET
- **URL**: `http://localhost:8080/api/users/all`
- **Headers**: 
  - `Authorization: Bearer <your_jwt_token>`

### Method 3: Database Schema

The `users` table has the following structure:

| Column Name   | Type          | Description                    |
|--------------|---------------|--------------------------------|
| id           | BIGINT        | Primary key (auto-increment)   |
| username     | VARCHAR       | Unique username                |
| email        | VARCHAR       | Unique email address           |
| password     | VARCHAR       | BCrypt hashed password         |
| created_at   | TIMESTAMP     | User creation timestamp        |
| updated_at   | TIMESTAMP     | Last update timestamp          |

### Sample SQL Queries

```sql
-- Get all users
SELECT * FROM users;

-- Get user by username
SELECT * FROM users WHERE username = 'testuser';

-- Get user by email
SELECT * FROM users WHERE email = 'test@example.com';

-- Count total users
SELECT COUNT(*) FROM users;

-- Get users created today
SELECT * FROM users WHERE DATE(created_at) = CURRENT_DATE;

-- Get user details (excluding password)
SELECT id, username, email, created_at, updated_at FROM users;
```

## Important Notes

1. **In-Memory Database**: The H2 database is in-memory, which means:
   - Data is stored in RAM
   - Data is lost when the application restarts
   - Perfect for development and testing

2. **Security**: 
   - H2 console is accessible without authentication (for development)
   - Passwords are encrypted using BCrypt
   - For production, use a persistent database (PostgreSQL, MySQL, etc.)

3. **Data Persistence**: 
   - To persist data between restarts, change the JDBC URL in `application.properties`:
     ```properties
     spring.datasource.url=jdbc:h2:file:./data/authdb
     ```
   - This will create a file-based database that persists data

