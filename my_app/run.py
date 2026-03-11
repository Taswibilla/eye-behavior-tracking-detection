from threading import Thread
from flask import Flask, render_template, redirect, request
from app1 import create_app1 as create_app1
from app2 import create_app2 as create_app2
from app3 import create_app3 as create_app3
from app4 import create_app4 as create_app4
from app5 import create_app5 as create_app5
import signal
import sys

# Create the Flask applications for app1, app2, app3, app4, and app5
app1 = create_app1()
app2 = create_app2()
app3 = create_app3()
app4 = create_app4()
app5 = create_app5()

# Function to create the main Flask application
def create_main_app():
    main_app = Flask(__name__)

    # Route for the main home page
    @main_app.route('/')
    def home():
        return render_template('home.html')

    # Route for the demo page
    @main_app.route('/demo')
    def demo():
        return render_template('demo.html')

    # Routes for redirecting to app1, app2, app3, app4, and app5
    @main_app.route('/app1')
    def redirect_to_app1():
        return redirect('http://localhost:5000')

    @main_app.route('/app2')
    def redirect_to_app2():
        return redirect('http://localhost:5001')

    @main_app.route('/app3')
    def redirect_to_app3():
        return redirect('http://localhost:5002')

    @main_app.route('/app4')
    def redirect_to_app4():
        return redirect('http://localhost:5004')

    @main_app.route('/app5')
    def redirect_to_app5():
        return redirect('http://localhost:5005')

    @main_app.route('/start_demo')
    def start_demo():
        # Your code to start the demo functionality
        return "Demo started"

    @main_app.route('/shutdown', methods=['POST'])
    def shutdown():
        shutdown_server()
        return 'Server shutting down...'

    def shutdown_server():
        func = request.environ.get('werkzeug.server.shutdown')
        if func is None:
            raise RuntimeError('Not running with the Werkzeug Server')
        func()

    return main_app

# Function to run app1 Flask application
def run_app1():
    app1.run(port=5000, debug=True, use_reloader=False)

# Function to run app2 Flask application
def run_app2():
    app2.run(port=5001, debug=True, use_reloader=False)

# Function to run app3 Flask application
def run_app3():
    app3.run(port=5002, debug=True, use_reloader=False)

def run_app4():
    app4.run(port=5004, debug=True, use_reloader=False)

def run_app5():
    app5.run(port=5005, debug=True, use_reloader=False)

# Function to run the main Flask application
def run_main_app():
    main_app = create_main_app()
    main_app.run(port=5003, debug=True, use_reloader=False)

# List of threads to manage
threads = []

# Function to start all applications using threads
def start_all_apps():
    global threads
    t1 = Thread(target=run_app1)
    t2 = Thread(target=run_app2)
    t3 = Thread(target=run_app3)
    t4 = Thread(target=run_app4)
    t5 = Thread(target=run_app5)
    t6 = Thread(target=run_main_app)
    threads = [t1, t2, t3, t4, t5, t6]

    for t in threads:
        t.start()

if __name__ == '__main__':
    start_all_apps()
