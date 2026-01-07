from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
try:
    from flask_mail import Mail, Message
    MAIL_AVAILABLE = True
except ImportError:
    MAIL_AVAILABLE = False
from sqlalchemy.orm import validates
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///superheroes.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 0)) if os.environ.get('MAIL_PORT') else 587
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True') == 'True'
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')

db = SQLAlchemy(app)
migrate = Migrate(app, db)
if MAIL_AVAILABLE:
    mail = Mail(app)
else:
    mail = None

# Models
class Hero(db.Model):
    __tablename__ = 'heroes'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    super_name = db.Column(db.String(100), nullable=False)
    hero_powers = db.relationship('HeroPower', backref='hero', cascade='all, delete-orphan')
    
    def to_dict(self, include=None):
        data = {'id': self.id, 'name': self.name, 'super_name': self.super_name}
        if include and 'hero_powers' in include:
            data['hero_powers'] = [{
                'id': hp.id, 'hero_id': hp.hero_id, 'power_id': hp.power_id,
                'strength': hp.strength, 'power': hp.power.to_dict()
            } for hp in self.hero_powers]
        return data

class Power(db.Model):
    __tablename__ = 'powers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500), nullable=False)
    hero_powers = db.relationship('HeroPower', backref='power', cascade='all, delete-orphan')
    
    @validates('description')
    def validate_description(self, key, description):
        if not description or len(description) < 20:
            raise ValueError("Description must be present and at least 20 characters long")
        return description
    
    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'description': self.description}

class HeroPower(db.Model):
    __tablename__ = 'hero_powers'
    id = db.Column(db.Integer, primary_key=True)
    strength = db.Column(db.String(20), nullable=False)
    hero_id = db.Column(db.Integer, db.ForeignKey('heroes.id'), nullable=False)
    power_id = db.Column(db.Integer, db.ForeignKey('powers.id'), nullable=False)
    
    @validates('strength')
    def validate_strength(self, key, strength):
        if strength not in ['Strong', 'Weak', 'Average']:
            raise ValueError("Strength must be 'Strong', 'Weak', or 'Average'")
        return strength
    
    def to_dict(self, include_relations=True):
        data = {'id': self.id, 'hero_id': self.hero_id, 'power_id': self.power_id, 'strength': self.strength}
        if include_relations:
            data['hero'] = self.hero.to_dict()
            data['power'] = self.power.to_dict()
        return data



# Routes
@app.route('/heroes')
def get_heroes():
    return jsonify([hero.to_dict() for hero in Hero.query.all()])

@app.route('/heroes/<int:id>')
def get_hero(id):
    hero = Hero.query.get(id)
    return jsonify(hero.to_dict(include=['hero_powers'])) if hero else (jsonify({'error': 'Hero not found'}), 404)

@app.route('/powers')
def get_powers():
    return jsonify([power.to_dict() for power in Power.query.all()])

@app.route('/powers/<int:id>')
def get_power(id):
    power = Power.query.get(id)
    return jsonify(power.to_dict()) if power else (jsonify({'error': 'Power not found'}), 404)

@app.route('/powers/<int:id>', methods=['PATCH'])
def update_power(id):
    power = Power.query.get(id)
    if not power:
        return jsonify({'error': 'Power not found'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'errors': ['Invalid or missing JSON']}), 400
    if 'description' in data:
        try:
            power.description = data['description']
            db.session.commit()
            return jsonify(power.to_dict())
        except ValueError as e:
            return jsonify({'errors': [str(e)]}), 400
    return jsonify(power.to_dict())

@app.route('/hero_powers', methods=['POST'])
def create_hero_power():
    data = request.get_json()
    if not data:
        return jsonify({'errors': ['Invalid or missing JSON']}), 400
    try:
        if not all(key in data for key in ['strength', 'hero_id', 'power_id']):
            return jsonify({'errors': ['Missing required fields']}), 400
            
        hero = Hero.query.get(data['hero_id'])
        power = Power.query.get(data['power_id'])
        if not hero or not power:
            return jsonify({'errors': ['Hero or Power not found']}), 400
        
        hero_power = HeroPower(strength=data['strength'], hero_id=data['hero_id'], power_id=data['power_id'])
        db.session.add(hero_power)
        db.session.commit()
        
        try:
            if MAIL_AVAILABLE and mail and app.config['MAIL_USERNAME']:
                msg = Message('New Hero Power Created', sender=app.config['MAIL_USERNAME'], recipients=['admin@superheroes.com'])
                msg.body = f"{hero_power.hero.name} now has {hero_power.power.name} with {hero_power.strength} strength."
                mail.send(msg)
        except Exception as e:
            app.logger.warning(f"Email failed: {e}")
        
        return jsonify(hero_power.to_dict()), 201
    except ValueError as e:
        db.session.rollback()
        return jsonify({'errors': [str(e)]}), 400
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error creating hero power")
        return jsonify({'errors': ['An error occurred']}), 400

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=os.environ.get('FLASK_DEBUG', 'False') == 'True')