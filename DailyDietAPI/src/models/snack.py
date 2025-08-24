
from src.db import db

class Snack(db.Model):
    __tablename__ = "snacks"

    id = db.Column(db.Integer, primary_key=True)        
    user_id = db.Column(db.Integer, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    date = db.Column(db.String(10), nullable=False)       
    time = db.Column(db.String(5), nullable=False)       
    dentro_dieta = db.Column(db.Boolean, nullable=False, default=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "date": self.date,
            "time": self.time,
            "dentro_dieta": self.dentro_dieta,
        }
