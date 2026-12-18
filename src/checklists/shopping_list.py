from flask import Blueprint,request,jsonify
from server import mydb

shopping_list_bp=Blueprint('shoping_lists',__name__)
@shopping_list_bp.get('/all_lists')
def all_checklist():
    cursor=mydb.cursor()
    sql='SELECT title , description , total_price , created_at FROM shopping_list'
    cursor.execute('USE smart_shopping')
    cursor.execute(sql)
    result =cursor.fetchall()
    list_row=cursor.rowcount
    if list_row==0:
        return jsonify({"message": " there is no list you can add"})
    cursor.close()
    return jsonify({
         'shopping list':result 
    })

@shopping_list_bp.get('/list/<int:listId>')
def shopping_list(listId):
    listId=request.args.get('listId')
    cursor=mydb.cursor()
    sql='SELECT title , description , total_price , created_at  FROM shopping_list WHERE listId=%s'
    cursor.execute('USE smart_shopping')
    cursor.execute(sql,(listId,))
    result= cursor.fetchone()
    list_row=cursor.rowcount()
    if list_row==0:
        return jsonify({"error":"list not found"})
    cursor.close()
    return jsonify({
         'result':result
    })

@shopping_list_bp.post('/new_list')
def new_shopping_list():
      data=request.get_json()  
      title=data.get('title')
      description=data.get('description')
      cursor=mydb.cursor()
      sql = 'INSERT INTO shopping_list (title, description) VALUES(%s, %s)'
      val = (title,description)
      cursor.execute("USE smart_shopping")
      cursor.execute(sql,val)
      mydb.commit()
      cursor.close()
      return jsonify({
          "message":"shopping list  create successfully" 
      })

@shopping_list_bp.patch('/update_list/<int:listId>')
def update_list(listId):
    data=request.get_json()
    fields=[]
    values=[]
    if 'title' in data:
        fields.append('title=%s')
        values.append(data['title'])

    if 'description'in data:
        fields.append('description=%s')
        values.append(data['description'])

    if not fields:
        return jsonify({'error':'enter detail for update'}) , 400
    cursor = mydb.cursor()
    cursor.execute('USE smart_shopping')
    cursor.execute("SELECT * FROM shopping_list WHERE listId=%s",(listId,))
    found = cursor.fetchone()
    if not found:
        cursor.close()
        return jsonify({"error":"list not found"}) , 404 
    sql = f"UPDATE shopping_list SET {', '.join(fields)} WHERE listId=%s"
    values.append(listId)
    cursor.execute(sql,tuple(values))

    mydb.commit()
    return 'list updated successfully'


@shopping_list_bp.delete('/delete_list/<int:listId>')
def delete_list(listId):
    cursor=mydb.cursor()
    cursor.execute('USE smart_shopping')
    cursor.execute('SELECT * FROM shopping_list WHERE listId=%s',(listId,))
    list_check=cursor.fetchone()
    if not  list_check:
        return jsonify({'error':'list not found'}), 404 
    sql="DELETE FROM shopping_list WHERE listId=%s"
    cursor.execute(sql,(listId,))
    cursor.close()
    mydb.commit()
    return 'deleted successfully'