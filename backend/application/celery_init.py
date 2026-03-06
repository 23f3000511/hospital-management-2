from celery import Celery, Task
from flask import Flask

class FlaskTask(Task):
    """Custom Celery task that runs within Flask application context."""
    flask_app: Flask = None 
    
    def __call__(self, *args: object, **kwargs: object):
        if self.flask_app:
            with self.flask_app.app_context():
                return self.run(*args, **kwargs)
        return self.run(*args, **kwargs)

def celery_init_app(app):
    celery_app = Celery(app.name, task_cls=FlaskTask)
    celery_app.config_from_object('celery_config')
    celery_app.set_default()
    
    # Set the Flask app on the task class
    celery_app.Task.flask_app = app
    
    app.extensions["celery"] = celery_app
    return celery_app

#for celeery worker: celery -A app.celery worker --pool=threads --loglevel=info
# for celery beat: celery -A app.celery beat --loglevel=info
#make sure ubuntu is on venv created