from django.template.response import TemplateResponse


def home(request):
    """Serve the frontend login.html as the site root."""
    # TemplateResponse will look for 'login.html' in TEMPLATES DIRS (we add FRONTEND_DIR)
    return TemplateResponse(request, 'login.html', {})


def serve_frontend_html(request, filename):
    """Serve arbitrary frontend html files located in the `frontend` folder.

    Example: request for 'register.html' will render 'register.html' template.
    """
    # Prevent directory traversal
    if '/' in filename or '..' in filename:
        return TemplateResponse(request, 'login.html', {}, status=400)
    return TemplateResponse(request, filename, {})

