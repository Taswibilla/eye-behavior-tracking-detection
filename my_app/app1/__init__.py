from flask import Flask

def create_app1():
    app1 = Flask(__name__, template_folder='templates')

    from .routes import app1_blueprint
    app1.register_blueprint(app1_blueprint)

    return app1
