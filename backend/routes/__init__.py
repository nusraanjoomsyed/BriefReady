from .analysis_route import bp as analysis_bp
from .brief_routes import bp as brief_bp
from .history_routes import bp as history_bp
from .project_routes import bp as project_bp
from .question_route import bp as question_bp
from .ui_routes import bp as ui_bp


def register_routes(app):
    rest = (project_bp, analysis_bp, question_bp, brief_bp, history_bp)
    for bp in rest if app.config["ENABLE_PROJECT_API"] else ():
        app.register_blueprint(bp, url_prefix="/api/projects")
    app.register_blueprint(ui_bp)
