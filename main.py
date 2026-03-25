from app import app
import routes  # noqa: F401
import firebase_db
from models import init_firebase_templates
import platform
import os

# Initialize Firebase with default templates if needed
init_firebase_templates()

if __name__ == "__main__":
    # Check if running on Windows
    if platform.system() == "Windows":
        # Use Flask's built-in server for development on Windows
        app.run(host="0.0.0.0", port=5000, debug=True)
    else:
        # Use Gunicorn on Unix-like systems
        try:
            from gunicorn.app.base import BaseApplication

            class StandaloneApplication(BaseApplication):
                def __init__(self, app, options=None):
                    self.options = options or {}
                    self.application = app
                    super().__init__()

                def load_config(self):
                    for key, value in self.options.items():
                        self.cfg.set(key.lower(), value)

                def load(self):
                    return self.application

            options = {
                'bind': '0.0.0.0:5000',
                'workers': 3,
                'threads': 2,
                'worker_class': 'gthread',
                'reload': True
            }

            StandaloneApplication(app, options).run()
        except ImportError:
            print("Gunicorn not available. Using Flask's development server instead.")
            app.run(host="0.0.0.0", port=5000, debug=True)
