from flask import Flask

def create_app4():
    app4 = Flask(__name__, template_folder='templates')

    from .routes import app4_blueprint
    app4.register_blueprint(app4_blueprint)

    return app4
