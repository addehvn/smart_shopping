from server import mydb
from jwt_handler import token_gen ,token_verify
from flask import Blueprint,jsonify,request
import bcrypt
user_bp=Blueprint('/users',__name__)


@user_bp.post('/signup')
def user_signup():
    user_detail=request.get_json()
    username=user_detail.get('username')
    name=user_detail.get('name')
    last_name=user_detail.get('last_name')
    email=user_detail.get('email')
    password=user_detail.get('password')
    phone_number=user_detail.get('phone_number')
    if not username:
        return jsonify({"error":"usrname cannot be empty"}),400
    if not name:
        return jsonify({"error":"name cannot be empty"}),400
    if not last_name :
        return jsonify({"error":"last name cannot be empty"}),400
    if not email:
        return jsonify({"error":"email cannot be empty"}),400
    if not password:
        return jsonify({"error":"password cannot be empty"}),400
    if not phone_number :
        return jsonify({"error":"phone number cannot be empty"}),400
    cursor= mydb.cursor()
    cursor.execute("USE smart_shopping")
    hashed_password=bcrypt.hashpw(password.encode('utf-8'),bcrypt.gensalt()).decode('utf-8')
    sql="INSERT INTO users(username,name,last_name,email,password,phone_number) VALUES(%s,%s,%s,%s,%s,%s)"
    values=(username,name,last_name,email,hashed_password,phone_number)
    cursor.execute(sql,tuple(values))
    userId=cursor.lastrowid
    cursor.close()
    mydb.commit()

    token=token_gen(userId)

    return jsonify({ 
            "message":"user created successfully",
            "token":token 
        })

@user_bp.post('/login/<int:userId>')
def user_login(userId):
        cursor=mydb.cursor()
        user_data=request.get_json()
        email=user_data.get('email')
        password=user_data.get('password')
        if not email:
            return jsonify({"error":"email cannot be empty"}),400
        if not password:
            return jsonify({"error":"password cannot be empty"}),400
        cursor.execute('USE smart_shopping')
        sql='SELECT userId ,email ,password FROM users WHERE email=%s'
        cursor.execute(sql,(email,))
        user=cursor.fetchone()
        db_userId,db_email,db_password=user
        check_password=bcrypt.checkpw(password.encode('utf-8'),db_password.encode('utf-8'))
        token=token_gen(db_userId)
        if not user: 
            return jsonify({"error":"email or password is wrong!"}), 401
        if not check_password:
            return jsonify({"error":"email or password is wrong!"}),401
        cursor.close()
        return jsonify({
            "messagae":"user logged in successfully",
            "token":token
        }), 200 

@user_bp.patch('update/<int:userId>')
def update_user(userId):
    user_data=request.get_json()
    username=user_data.get('username')
    name=user_data.get('name')
    last_name=user_data.get('last_name')
    email=user_data.get('email')
    password=user_data.get('password')
    phone_number=user_data.get('phone_number')
    token=request.headers.get('Authorization')
    if not token:
            return jsonify({
                'error':'token required!'
            }),401
    token=token.split(' ')[1]
    payload=token_verify(token)
    if payload is None:
             return jsonify({
                  'error':'expired token!'
            }),401
    if payload['userId']!=userId:
            return jsonify({
                'error':'Unauthorized'
            }),403
    cursor=mydb.cursor()
    fields=[]
    values=[]

    if username in user_data:
        fields.append('username=%s')
        values.append(user_data['username'])

    if name in user_data:
            fields.append('name=%s')
            values.append(user_data['name'])
    
    if last_name in user_data:
            fields.append('last_name=%s')
            values.append(user_data['last_name'])

    if email in user_data:
            fields.append('email=%s')
            values.append(user_data['email'])

    if password in user_data:
            fields.append('password=%s')
            values.append(user_data['password'])

    if phone_number in user_data:
            fields.append('phone_number=%s')
            values.append(user_data['phone_number'])

    
    cursor.execute('USE smart_shopping')
    sql=f'UPDATE users SET {', '.join(fields)} WHERE userId=%s'
    values.append(userId)
    cursor.execute(sql,tuple(values))
    mydb.commit()
    cursor.close()
    return jsonify({
         "message":"user updated successfully"
    }),200


@user_bp.delete('/delete/<int:userId>')
def delte_user(userId):
    token =request.headers.get('Authorization')
    if not token :
             return jsonify({
                  'error':'token is required'
             }),401
    token=token.split(' ')[1]
    payload=token_verify(token)
    cursor=mydb.cursor()
    cursor.execute('USE smart_shopping')
    sql='DELETE FROM users WHERE userId=%s'
    cursor.execute(sql,(userId,))
    mydb.commit()
    cursor.close()
    if payload is None:
        return jsonify({'error':'expired token!'}),403
    if payload['user_id']!=userId:
         return jsonify({
              'error':'Unauthorized'
         }),401
    return jsonify({
        "Message":"user deleted successfully"
    }),200 


