from flask import Flask
from shopping_list import shopping_list_bp
from users import user_bp

app = Flask(__name__)

app.register_blueprint(shopping_list_bp, url_prefix='/shopping_lists')
app.register_blueprint(user_bp , url_prefix='/users')
if __name__ =='__main__':
  app.run(debug=True)
