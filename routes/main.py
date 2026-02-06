from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Destination
from datetime import datetime

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@bp.route('/dashboard')
@login_required
def dashboard():
    # Fetch destinations by status
    visited = Destination.query.filter_by(user_id=current_user.id, status='visited').order_by(Destination.date_added.desc()).all()
    upcoming = Destination.query.filter_by(user_id=current_user.id, status='upcoming').order_by(Destination.travel_date.asc()).all()
    planned = Destination.query.filter_by(user_id=current_user.id, status='planned').order_by(Destination.date_added.desc()).all()
    
    return render_template('dashboard.html', visited=visited, upcoming=upcoming, planned=planned)

@bp.route('/add_destination', methods=['POST'])
@login_required
def add_destination():
    city = request.form.get('city')
    country = request.form.get('country')
    status = request.form.get('status')
    date_str = request.form.get('travel_date')
    
    travel_date = None
    if date_str:
        try:
            travel_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            pass
            
    new_dest = Destination(
        user_id=current_user.id,
        city=city,
        country=country,
        status=status,
        travel_date=travel_date
    )
    
    db.session.add(new_dest)
    db.session.commit()
    
    flash(f'Added {city} to your {status} list!', 'success')
    return redirect(url_for('main.dashboard'))

@bp.route('/delete_destination/<int:id>')
@login_required
def delete_destination(id):
    dest = Destination.query.get_or_404(id)
    if dest.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('main.dashboard'))
        
    db.session.delete(dest)
    db.session.commit()
    flash('Destination removed', 'success')
    return redirect(url_for('main.dashboard'))

@bp.route('/recommendations')
@login_required
def recommendations():
    # Gather user history
    destinations = Destination.query.filter_by(user_id=current_user.id).all()
    history = [{'city': d.city, 'status': d.status} for d in destinations]
    
    if not history:
        flash("Add some destinations to your dashboard so I can learn your taste!", "info")
        return render_template('recommendations.html', recommendations=[])

    # Import here to avoid circular dependencies if any
    from services.ai_service import get_travel_recommendations
    from services.image_service import get_destination_image
    
    ai_data = get_travel_recommendations(history)
    
    recommendations = []
    if ai_data and 'recommendations' in ai_data:
        for rec in ai_data['recommendations']:
            rec['image_url'] = get_destination_image(rec['city'])
            recommendations.append(rec)
    else:
        # Fallback if AI fails (e.g. Ollama not running)
        flash("AI Service unavailable (is Ollama running?). Showing sample data.", "error")
        recommendations = [
            {'city': 'Kyoto', 'country': 'Japan', 'reason': 'Based on your love for history.', 'image_url': get_destination_image('Kyoto')},
            {'city': 'Reykjavik', 'country': 'Iceland', 'reason': 'Perfect for adventure seekers.', 'image_url': get_destination_image('Iceland')},
            {'city': 'Santorini', 'country': 'Greece', 'reason': 'Relaxing vibes and great views.', 'image_url': get_destination_image('Santorini')}
        ]
            
    return render_template('recommendations.html', recommendations=recommendations)

@bp.route('/flights', methods=['GET', 'POST'])
@login_required
def flights():
    results = None
    search_params = {}
    
    if request.method == 'POST':
        origin = request.form.get('origin').upper()
        destination = request.form.get('destination').upper()
        date = request.form.get('date')
        max_price = request.form.get('max_price')
        
        search_params = {'origin': origin, 'destination': destination, 'date': date, 'max_price': max_price}
        
        from services.flight_service import flight_service
        results = flight_service.search_flights(origin, destination, date, max_price)
        
    return render_template('flights.html', results=results, params=search_params)
