import sys
import os

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine, Base
from app.models import Domain, User, RoleEnum
from app.domains import DOMAIN_SCHEMAS
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def seed_db():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    print("Seeding domains...")
    for domain_key, schema in DOMAIN_SCHEMAS.items():
        existing = db.query(Domain).filter(Domain.name == domain_key).first()
        if not existing:
            domain = Domain(
                name=domain_key,
                display_name=schema["display_name"],
                schema_json=schema
            )
            db.add(domain)
    
    # Create an admin user for testing
    admin_email = "admin@example.com"
    existing_admin = db.query(User).filter(User.email == admin_email).first()
    if not existing_admin:
        print("Creating default admin user (admin@example.com / password)...")
        hashed = pwd_context.hash("password")
        admin = User(email=admin_email, hashed_password=hashed, role=RoleEnum.admin)
        db.add(admin)

    # Create a normal user for testing
    user_email = "user@example.com"
    existing_user = db.query(User).filter(User.email == user_email).first()
    if not existing_user:
        print("Creating default normal user (user@example.com / password)...")
        hashed = pwd_context.hash("password")
        user = User(email=user_email, hashed_password=hashed, role=RoleEnum.user)
        db.add(user)
        
    db.commit()
    db.close()
    print("Database seeding completed.")

if __name__ == "__main__":
    seed_db()
