from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from . import db
from .models import Card
from werkzeug.utils import secure_filename
import os

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/profile')
@login_required
def profile():
    return render_template('profile.html', name=current_user.name, cards=current_user.cards)

@main.route('/add_card', methods=['POST'])
@login_required
def add_card():
    card_name = request.form.get('card_name')
    card_set = request.form.get('card_set')
    photo = request.files['photo']

    if photo:
        filename = secure_filename(photo.filename)
        upload_folder = current_app.config['UPLOAD_FOLDER']
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
        photo.save(os.path.join(upload_folder, filename))

        new_card = Card(
            name=card_name,
            card_set=card_set,
            photo=filename,
            owner=current_user
        )
        db.session.add(new_card)
        db.session.commit()
        flash('Card added successfully!')
    else:
        flash('Please select a photo to upload.')

    return redirect(url_for('main.profile'))