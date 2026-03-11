from flask import Flask

def create_app3():
    app3 = Flask(__name__, template_folder='templates')

    from .routes import app3_blueprint
    app3.register_blueprint(app3_blueprint)

    return app3
