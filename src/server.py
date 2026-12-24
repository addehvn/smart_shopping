import mysql.connector
from dotenv import load_dotenv
import os 
import jwt
import datetime
load_dotenv()

host=os.getenv('host')
user=os.getenv('user')
password=os.getenv('password')
database=os.getenv('database')
mydb=mysql.connector.connect(
  host=host,
  user=user,
  password=password,
  database=database
)

