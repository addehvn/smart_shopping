from server import mydb
from flask import jsonify,Blueprint,request
from jwt_handler import token_verify
history_bp=Blueprint('history',__name__)


@history_bp.get('/all_histories')
def all_histories():
    cursor=mydb.cursor()
    cursor.execute('USE smart_shopping')
    token =request.headers.get('Authorization')
    if not token:
        cursor.close()
        return jsonify({
            'error':'token required'
        }),401
    token=token.split()
    if len(token)!= 2 or token[0]!='Bearer':
        cursor.close()
        return jsonify({
            'error':'token invalid'
        }),401
    token=token[1]
    payload=token_verify(token)
    if not payload:
        cursor.close()
        return jsonify({
            'error':'Unauthorized'
        }),403
    userId=payload['userId']

    sql='''
        SELECT sl.title,i.title,i.description,sl.total_price,sl.updated_at
        FROM items i 
        JOIN shopping_list sl
        WHERE sl.userId=%s 
        ORDER BY sl.updated_at DESC
    '''
    cursor.execute(sql,(userId,))
    result=cursor.fetchall()
    cursor.close()
    return jsonify({
        'message':result
    }),200

@history_bp.get('/history/<from_updated_at>/<to_updated_at>')
def selected_history(from_updated_at,to_updated_at):
    cursor=mydb.cursor()
    token=request.headers.get('Authorization')
    if not token :
        cursor.close()
        return jsonify({
            'error':'token required '
        }),401

    token=token.split()
    if len(token)!=2 or token[0]!='Bearer':
        cursor.close()
        return jsonify({
            'error':'token invalid'
        }),401
    token=token[1]
    payload=token_verify(token)

    if not payload:
        cursor.close()
        return jsonify({
            'error':'invalid or expiured token'
        }),401

    userId=payload['userId']

    sql=('''
      SELECT sl.title,i.title,i.description,sl.total_price,sl.updated_at
      FROM items i  
      JOIN shopping_list sl 
      ON i.listId=sl.listId
      WHERE DATE(sl.updated_at)>=%s AND DATE(sl.updated_at)<=%s AND sl.userId=%s 
      ORDER BY sl.updated_at DESC
    ''')
    cursor.execute(sql,(from_updated_at,to_updated_at,userId))

    result=cursor.fetchall()

    cursor.close()
    return jsonify({
        'message':result
    }),200  