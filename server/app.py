"""
Window-Beacon Server
Flask application -- just a skeleton for now.
"""

import argparse
from flask import Flask

app = Flask(__name__)

@app.route('/')
def index():
    return "Window-Beacon server running."

def main():
    parser = argparse.ArgumentParser(description='Window-Beacon Server')
    parser.add_argument('--port', type=int, default=5000)
    args = parser.parse_args()

    print()
    print("=" * 50)
    print("  Window-Beacon Server")
    print("=" * 50)
    print(f"  Port: {args.port}")
    print("=" * 50)

    app.run(host='0.0.0.0', port=args.port)

if __name__ == '__main__':
    main()
