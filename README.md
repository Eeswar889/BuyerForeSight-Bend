# BuyerForeSight Backend Assignment

User Management REST API built with Python, Flask, and JSON file storage.

## Stack

- Python
- Flask
- JSON file persistence
- Swagger UI with Flasgger

## Implemented Requirements

- `GET /users`
- `GET /users/:id`
- `POST /users`
- `PUT /users/:id`
- `DELETE /users/:id`
- Search with `?search=`
- Sorting with `?sort=name&order=asc`

## Project Structure

```text
.
|-- app.py
|-- backend
|   |-- __init__.py
|   |-- models.py
|   |-- routes.py
|   |-- storage.py
|   `-- validation.py
|-- data
|   `-- users.json
|-- tests
|   `-- test_api.py
`-- requirements.txt
```

## Setup

If Python is already installed:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

In this workspace, the app was run with:

```powershell
& 'C:\Users\Sai Kiran\AppData\Local\Programs\Python\Python312\python.exe' app.py
```

## Run

Application base URL:

```text
http://127.0.0.1:5000
```

Swagger UI:

```text
http://127.0.0.1:5000/apidocs/
```

Health check:

```text
http://127.0.0.1:5000/health
```

## API Examples

Create a user:

```powershell
curl -X POST http://127.0.0.1:5000/users `
  -H "Content-Type: application/json" `
  -d "{\"name\":\"Alice Johnson\",\"email\":\"alice@example.com\"}"
```

List users:

```powershell
curl http://127.0.0.1:5000/users
```

Search users:

```powershell
curl "http://127.0.0.1:5000/users?search=alice"
```

Sort users:

```powershell
curl "http://127.0.0.1:5000/users?sort=name&order=asc"
```

Get one user:

```powershell
curl http://127.0.0.1:5000/users/<user_id>
```

Update a user:

```powershell
curl -X PUT http://127.0.0.1:5000/users/<user_id> `
  -H "Content-Type: application/json" `
  -d "{\"name\":\"Alice Smith\",\"email\":\"alice.smith@example.com\"}"
```

Delete a user:

```powershell
curl -X DELETE http://127.0.0.1:5000/users/<user_id>
```

## Response Behavior

- `201` for successful user creation
- `200` for successful fetch, update, delete, and health check
- `400` for invalid input or invalid sort order
- `404` when a user does not exist

## Testing

Run the test suite with:

```powershell
& 'C:\Users\Sai Kiran\AppData\Local\Programs\Python\Python312\python.exe' -m unittest discover -s tests -v
```

The tests cover:

- Health endpoint
- Create and fetch user
- Search and sorting
- Update user
- Delete user
- Validation failures
- Invalid query handling
