from flask import Flask

def create_app2():
    app2 = Flask(__name__, template_folder='templates')

    from .routes import app2_blueprint
    app2.register_blueprint(app2_blueprint)

    return app2
