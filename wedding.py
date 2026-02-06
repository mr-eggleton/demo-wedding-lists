# wedding.py - wedding functionality
from flask import Blueprint, render_template, request, redirect

# models.py
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, MappedAsDataclass, Mapped, mapped_column
from sqlalchemy import ForeignKey


# Base that adds dataclass behaviors to mapped classes
class Base(MappedAsDataclass, DeclarativeBase):
    pass


wedding_bp = Blueprint('wedding', __name__)
db = SQLAlchemy(model_class=Base)


class Wedding(db.Model):
    __tablename__ = "weddings"

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    name: Mapped[str] = mapped_column(db.String(50), nullable=False, unique=True)
    user_id: Mapped[str] = mapped_column(db.String(100), nullable=True) # whos wedding it is

    def __repr__(self):
        return self.name


class Gift(db.Model):
    __tablename__ = "gifts"

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    name: Mapped[str] = mapped_column(db.String(200), nullable=False)
    url: Mapped[str] = mapped_column(db.String(300), nullable=True)
    user_id: Mapped[str] = mapped_column(db.String(100), nullable=True)  # who is buying it  
    wedding_id: Mapped[int] = mapped_column(ForeignKey('weddings.id'), nullable=False)
    done: Mapped[bool] = mapped_column(db.Boolean, default=False)

    @property
    def wedding(self):
        return db.session.get(Wedding, self.wedding_id)


@wedding_bp.route('/')
def home():
    gifts = Gift.query.filter_by(user_id="default").all()
    weddings = Wedding.query.all()
    return render_template('index.html', gifts=gifts, weddings=weddings)


@wedding_bp.route('/add', methods=['POST'])
def add():
    gift_name = request.form['gift']
    wedding_id = request.form.get('wedding_id', type=int)
    if not wedding_id:
        return redirect('/')
    new_gift = Gift(name=gift_name, wedding_id=wedding_id, user_id="default")
    db.session.add(new_gift)
    db.session.commit()
    return redirect('/')


@wedding_bp.route('/toggle/<int:gift_id>')
def toggle(gift_id):
    gift = Gift.query.get(gift_id)
    if gift and gift.user_id == "default":
        gift.done = not gift.done
        db.session.commit()
    return redirect('/')


@wedding_bp.route('/delete/<int:gift_id>')
def delete(gift_id):
    gift = Gift.query.get(gift_id)
    if gift and gift.user_id == "default":
        db.session.delete(gift)
        db.session.commit()
    return redirect('/')


def init_app(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()
        # Seed initial weddings if they don't exist
        if Wedding.query.count() == 0:
            wedding_1 = Wedding(name="James and Zara's Wedding", user_id="james")
            wedding_2 = Wedding(name="Dan and Alex's Wedding", user_id="alex")
            db.session.add(wedding_1)
            db.session.add(wedding_2)
            db.session.commit()

            air_fryer = Gift(
                name="Dual Zone Air Fryer",
                url="https://www.amazon.co.uk/Keplin-Dual-Zone-Fryer-Energy-Saving/dp/B0DJDNZF17/",
                user_id=None,
                wedding_id=wedding_1.id)

            sofa = Gift(
                name="4-Seater Right Hand Facing Corner Sofa",
                url="https://www.amazon.co.uk/SOFASELECTIONUK-LTD-Scatter-4-Seater-Facing/",
                done=False,
                user_id="default",
                wedding_id=wedding_2.id)
            db.session.add(air_fryer)
            db.session.add(sofa)
            db.session.commit()
