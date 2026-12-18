from flask import Flask
from checklists.shopping_list import shopping_list_bp
app = Flask(__name__)

app.register_blueprint(shopping_list_bp, url_prefix='/shopping_lists')

if __name__ =='__main__':
  app.run(debug=True)
