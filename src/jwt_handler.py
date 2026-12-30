import datetime
import os 
import jwt 
from flask import jsonify
JWT_SECRET_KEY=os.getenv('JWT_SECRET_KEY')

def token_gen(userId):
  payload={
    'userId':userId,
    'exp':datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=24)
  }
  token= jwt.encode(payload,JWT_SECRET_KEY,algorithm='HS256')
  return token

def token_verify(token):
  try:
    payload=jwt.decode(
      token,
      JWT_SECRET_KEY,
      algorithms=['HS256']
    )
  except jwt.ExpiredSignatureError:
    return None
  except jwt.InvalidTokenError:
    return None
  return payload