from flask import Blueprint,request,jsonify
from server import mydb
from jwt_handler import token_verify
from price import calculate_price

shopping_list_bp=Blueprint('shopping_lists',__name__)
@shopping_list_bp.get('/all_lists/<int:userId>')
def all_checklist(userId):
    cursor=mydb.cursor()
    token=request.headers.get('Authorization')
    cursor.execute('USE smart_shopping')

    if not token:
        cursor.close()
        return jsonify({
            "error":"token required!"}),401
    token=token.split()
    if len(token)!=2 or token[0]!='Bearer':
            cursor.close()
            return jsonify({
                    'error':'invalid header!'
            }),401
    token=token[1]
    payload=token_verify(token)
    if payload is None:
            cursor.close()
            return jsonify({
                "error":"token expired!"
            }),401
    if payload['userId']!=userId:
        return jsonify({
            "error":"Unauthorized!"
        }),403
    
    sql='SELECT title , description , total_price , created_at FROM shopping_list WHERE userId=%s'
    cursor.execute(sql,(userId,))
    result =cursor.fetchall()
    if not result:
        cursor.close()
        return jsonify({
            'error':'there is not shopping_list'
        }), 404
    cursor.close()
    return jsonify({
         'shopping list':result 
    })

@shopping_list_bp.get('/list/<int:listId>/<int:userId>')
def shopping_list(listId,userId):
    cursor=mydb.cursor()
    cursor.execute('USE smart_shopping')
    sql='SELECT title , description , total_price , created_at  FROM shopping_list WHERE listId=%s and userId=%s'
    token=request.headers.get('Authorization')

    if not token :
        cursor.close()
        return jsonify({
            'error':'token required!'
        }),401
    token=token.split()
    if len(token)!=2 or token[0]!='Bearer':
         return jsonify({
              'error':'header invalid!'
         }),401
    token=token[1]
    payload=token_verify(token)
    if payload is None:
        cursor.close()
        return jsonify({
            'error':'token expired!'
        }),401
    if payload['userId']!=userId:
        return jsonify({
            'error':'Unauthorized!'
        }),403
    
    cursor.execute(sql,(listId,userId,))
    result= cursor.fetchone()
    if not result:
        cursor.close()
        cursor.close()
        return jsonify({
            "error":"list not found"
            }),404
    cursor.close()
    return jsonify({
         'result':result
    }),200

@shopping_list_bp.post('/new_list')
def new_shopping_list():
      cursor=mydb.cursor()
      data=request.get_json()  
      title=data.get('title')
      description=data.get('description')
      token = request.headers.get('Authorization')
      cursor.execute("USE smart_shopping")

      if not token:
          cursor.close()
          return jsonify({
              'error':'token required!'
          }),401
      token=token.split()
      if len(token)!=2 or token[0]!='Bearer':
           return jsonify({
                'error':'header invalid!'
           }),401
      token=token[1]
      payload=token_verify(token)
      if payload is None:
          cursor.close()
          return jsonify({'error':'Unauthorized'}),401
      userId=payload['userId']
    
      sql = 'INSERT INTO shopping_list (title, description, userId) VALUES(%s, %s, %s)'
      val = (title,description,userId)
      cursor.execute(sql,val)
      mydb.commit()
      cursor.close()
      return jsonify({
          "message":"shopping list  create successfully" 
      }),200

@shopping_list_bp.patch('/update_list/<int:listId>/<int:userId>')
def update_list(listId,userId):
    data=request.get_json()
    cursor = mydb.cursor()
    cursor.execute('USE smart_shopping')
    fields=[]
    values=[]
    token=request.headers.get('Authorization')
    if not token :
        cursor.close()
        return jsonify({
            'error':'token required!'
        }),401
    token=token.split()
    if len(token)!=2 or token[0]!='Bearer':
         return jsonify({
              'error':'header invalid!'
         }),401
    token=token[1]
    payload=token_verify(token)
    if payload is None:
        cursor.close()
        return jsonify({
            'error':'token expired!'
        }),401
    if payload['userId']!=userId:
        return jsonify({
            'error':'Unauthorized!'
        }),403

    cursor.execute('SELECT userId FROM shopping_list WHERE userId=%s AND listId=%s',(userId,listId))
    check_user=cursor.fetchone()
    if check_user is None :
        cursor.close()
        return jsonify({
             'error':'list is not valid'
        }),403
    
    if 'title' in data:
        fields.append('title=%s')
        values.append(data['title'])

    if 'description'in data:
        fields.append('description=%s')
        values.append(data['description'])
    if not fields:
        cursor.close()
        return jsonify({'error':'enter detail for update'}) , 400
    cursor.execute("SELECT * FROM shopping_list WHERE listId=%s and userId=%s",(listId,userId))
    found = cursor.fetchone()
    if not found:
            cursor.close()
            return jsonify({"error":"list not found"}) , 404 
    sql = f"UPDATE shopping_list SET {', '.join(fields)} WHERE listId=%s and userId=%s"
    values.append(listId,)
    values.append(userId)
    cursor.execute(sql,tuple(values))

    mydb.commit()
    cursor.close()
    return 'list updated successfully'


@shopping_list_bp.delete('/delete_list/<int:listId>/<int:userId>')
def delete_list(listId,userId):
    cursor=mydb.cursor()
    token=request.headers.get('Authorization')
    cursor.execute('USE smart_shopping')
    if not token :
        cursor.close()
        return jsonify({
            'error':'token required!'
        }),401
    token=token.split()
    if len(token)!=2 or token[0] != 'Bearer':
         return jsonify({
              'error':'header invalid!'
         }),401
    token=token[1]
    payload=token_verify(token)
    if payload is None:
        cursor.close()
        return jsonify({
            'error':'token expired!'
        }),401
    if payload['userId']!=userId:
        return jsonify({
            'error':'Unauthorized!'
        }),403

    cursor.execute('SELECT userId FROM shopping_list WHERE userId=%s AND listId=%s',(userId,listId))
    check_user=cursor.fetchone()
    if check_user is None :
        cursor.close()
        return jsonify({
            'error':'list is not valid'
        }),403
        
    cursor.execute('SELECT * FROM shopping_list WHERE listId=%s and userId=%s',(listId,userId))
    list_check=cursor.fetchone()
    if not  list_check:
        cursor.close()
        return jsonify({'error':'list not found'}), 404 
    sql="DELETE FROM shopping_list WHERE listId=%s and userId=%s"
    cursor.execute(sql,(listId,userId,))
    cursor.close()
    mydb.commit()
    return 'deleted successfully'