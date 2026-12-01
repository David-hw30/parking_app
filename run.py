from app import create_app, db


class Config:
    SQLALCHEMY_DATABASE_URI = "sqlite:///hw.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


app = create_app(Config)


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
