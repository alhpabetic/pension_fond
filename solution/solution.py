import jwt
import datetime

SECRET_KEY = 'P@ssw0rD'

payload = {
    'username': 'hacker',
    'role': 'admin',
    'iat': datetime.datetime.utcnow(),
    'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
}

token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')
print("Поддельный токен:", token)