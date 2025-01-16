from flask import Blueprint

position = Blueprint('position', __name__)

from . import views 