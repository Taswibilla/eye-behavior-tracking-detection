from flask import Flask

def create_app5():
    app5 = Flask(__name__, template_folder='templates')

    from .routes import app5_blueprint
    app5.register_blueprint(app5_blueprint)

    return app5
