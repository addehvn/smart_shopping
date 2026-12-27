from server import mydb


def calculate_price(listId):
  cursor=mydb.cursor()

  cursor.execute('SELECT SUM(price) FROM items WHERE listId=%s',(listId,))
  result=cursor.fetchone()
  return result[0]

