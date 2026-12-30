from flask import Blueprint, request , jsonify
from server import mydb
from jwt_handler import token_verify
from price import calculate_price

item_bp=Blueprint('items',__name__)

@item_bp.get('/get_all/<int:listId>/<int:userId>')
def get_all(listId,userId):
    token=request.headers.get('Authorization')
    cursor=mydb.cursor()
    cursor.execute('USE smart_shopping')

    if not token:
      cursor.close()
      return jsonify({
          "error":"token invalid!"
      }),403
    token=token.split()
    if len(token)!=2 or token[0] != 'Bearer':
      cursor.close()
      return jsonify({
        "error":" header invalid!"
      }),401
    token=token[1]
    payload=token_verify(token)
    if payload is None:
      cursor.close()
      return jsonify({
        'error':'Unauthorized'
      }),401
    if payload['userId']!=userId:
      cursor.close()
      return jsonify({
        'message':'Unauthorized!'
      }),403

    cursor.execute(
       'SELECT userId FROM shopping_list WHERE userId=%s AND listId=%s',
       (userId,listId)
    )

    check_user=cursor.fetchone()

    if check_user is None:
       cursor.close()
       return jsonify({
          'error':'list not valid'
       }),403
    
    sql='SELECT title , description , price FROM items WHERE listId=%s'
    cursor.execute(sql,(listId,))
    result=cursor.fetchall()
    cursor.close()
    return jsonify({
      'error':'All items',
      'items':result
    }),200

@item_bp.get('get_one/<int:listId>/<int:itemId>/<int:userId>')
def get_one(listId,itemId,userId):
    cursor=mydb.cursor()
    token=request.headers.get('Authorization')
    if not token:
      cursor.close()
      return jsonify({
        'error':'token invalid'
      }),403
    token=token.split()
    if len(token)!=2 or token[0]!='Bearer':
      cursor.close()
      return jsonify({
        'error':'header invalid!'
      }),401
    token=token[1]
    payload=token_verify(token)

    if  payload is None: 
      cursor.close()
      return jsonify({
        'error':'Unauthorized'
      }),401
    if payload['userId']!=userId:
      cursor.close()
      return jsonify({
        'error':'Unauthorized!'
      }),403
    check_user=cursor.fetchone()

    if check_user is None:
       cursor.close()
       return jsonify({
          'error':'list not valid'
       }),403
    cursor.execute('USE smart_shopping')
    sql='SELECT title , description FROM items WHERE listId=%s and itemId=%s'
    cursor.execute(sql,(listId,itemId))
    result=cursor.fetchone()
    cursor.execute(f'UPDATE shopping_list  SET total_price={calculate_price(listId)} WHERE listId=%s',(listId,))
    cursor.close()
    return jsonify({
       'message':result
    }),200 

@item_bp.post('/new_item/<int:listId>')
def new_item(listId):
    cursor=mydb.cursor()
    data=request.get_json()
    token=request.headers.get('Authorization')

    if not token:
            cursor.close()
            return jsonify({
                'error':'token invalid'
            }),401
    
    token=token.split()


    if len(token)!=2 or token[0]!='Bearer':
       cursor.close()
       return jsonify({
          'error':'token expired!'
       }),401
    
    token=token[1]
    payload=token_verify(token)
    userId=payload['userId']
    if payload is None:
       cursor.close()
       return jsonify({
          'error':'token invalid'
       }),401
    cursor.execute('Use smart_shopping')
    cursor.execute(
       'SELECT userId FROM shopping_list WHERE userId=%s AND listId=%s',
       (userId,listId)
    )
    check_user=cursor.fetchone()

    if check_user is None:
       cursor.close()
       return jsonify({
          'error':'list not found'
       }),403

    sql='INSERT INTO items(listId, title , description , price, done) VALUES (%s,%s,%s,%s,%s) '
    values=(listId,data['title'],data['description'],data['price'],data['done'])
    cursor.execute(sql,values)
    
    
    cursor.execute(f'UPDATE shopping_list  SET total_price={calculate_price(listId)} WHERE listId=%s',(listId,))

    mydb.commit()
    cursor.close()
    return jsonify({
       'message':'created successfully'
    }),200  

@item_bp.patch('update/<int:listId>/<int:itemId>')
def update_item(listId,itemId):
    cursor=mydb.cursor()
    data=request.get_json()
    token=request.headers.get('Authorization')

    if not token:
        cursor.close()
        return jsonify({
          'error':'token expired!'
        }),401
    
    token=token.split()

    if len(token)!=2 or token[0]!= 'Bearer':
      return jsonify({
        'error':'header invalid!'
      }),403 
    
    token=token[1]
    payload=token_verify(token)
    if payload is None:
      return jsonify({
        'error':'token invalid!'
      }),401
    userId=payload['userId']

    cursor.execute('USE smart_shopping')
    cursor.execute(
       'SELECT userId FROM shopping_list WHERE userId=%s AND listId=%s', 
       (userId,listId)
    )
    check_user=cursor.fetchone()

    if check_user is None:
       cursor.close()
       return jsonify({
          'error':'list not valid'
       }),403


    cursor.execute('USE smart_shopping')
    fields=[]
    values=[]

    if 'title' in data:
        fields.append('title=%s')
        values.append(data['title'])

    if 'description' in data:
        fields.append('description=%s')
        values.append(data['description'])

    if 'price' in data:
       fields.append('price=%s')
       values.append(data['price'])

    if 'done' in data:
       fields.append('done=%s')
       values.append(data['done'])

    if not fields:
       cursor.close()
       return jsonify({
          'error':'fields can not be empty!'
       }),401
    
    sql=f"UPDATE items SET {' ,'.join(fields)} WHERE itemId=%s AND listId=%s"
    values.append(itemId)
    values.append(listId)
    cursor.execute(sql,tuple(values))
 
    mydb.commit()
    cursor.close()
    return jsonify({
      'message':'updated successfully'
    }),200

@item_bp.delete('delete/<int:listId>/<int:itemId>')
def delete_item(listId,itemId):
    cursor=mydb.cursor()
   
    token=request.headers.get('Authorization')
    if not token :
       cursor.close()
       return jsonify({
          'error':'token invalid'
       }),401

    token=token.split()

    if len(token)!=2 or token[0]!='Bearer':
       cursor.close()
       return jsonify({
          'error':'token invalid'
       }),401
    token=token[1]
    payload=token_verify(token)
    userId=payload['userId']
    if payload is None :
       cursor.close()
       return jsonify({
          'error':'token invalid'
       }),401
    
    cursor.execute('USE smart_shopping')

    cursor.execute(
       'SELECT userId FROM shopping_list WHERE userId=%s AND listId =%s',
       (userId,listId)
       )

    check_user=cursor.fetchone()

    if check_user is None:
       cursor.close()
       return jsonify({
          'error':'item not valid'
       }),403

    sql='DELETE FROM items WHERE listId=%s AND  itemId=%s'
    values=(listId,itemId)
    cursor.execute(sql,values)
    cursor.execute(f'UPDATE shopping_list SET total_price={calculate_price(listId)} WHERE listId=%s',(listId,))
    check_item=cursor.rowcount
    if check_item==0:
       cursor.close()
       return jsonify({
          'error':'item not foud'
       }),404
    
    mydb.commit()
    cursor.close()
    return jsonify({
       'message':'item deleted successfully'
    }),200

