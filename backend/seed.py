"""
Database seeding script with Faker.

This script generates fake data for testing and development purposes.
"""

import sys
from faker import Faker
from datetime import datetime, timedelta
import random
from sqlalchemy import insert
from database import SessionLocal
from models import User, UserRole, Dooh, Campaign, campaign_dooh_association
from auth import hash_password

fake = Faker('fr_FR')  # French locale for more localized data


def clear_database(db):
    """Clear all data from the database"""
    print("🗑️  Clearing existing data...")
    db.query(Campaign).delete()
    db.query(Dooh).delete()
    db.query(User).delete()
    db.commit()
    print("✅ Database cleared!")


def create_users(db, count=10):
    """Create fake users"""
    print(f"👥 Creating {count} users...")
    users = []

    # Create default admin user
    admin_user = User(
        pseudo='admin',
        email='admin@dooh.com',
        password_hash=hash_password('admin123'),
        role=UserRole.ADMIN,
        last_connexion_date=None,
        created_at=fake.date_time_between(start_date='-1y', end_date='-30d'),
    )
    admin_user.updated_at = admin_user.created_at
    db.add(admin_user)
    users.append(admin_user)

    # Create random users
    for i in range(count - 1):
        # Mix of admins and regular users
        role = UserRole.ADMIN if i == 0 else UserRole.USER
        password = 'admin123' if role == UserRole.ADMIN else 'user123'

        user = User(
            pseudo=fake.user_name() + str(random.randint(100, 999)),
            email=fake.email(),
            password_hash=hash_password(password),
            role=role,
            last_connexion_date=fake.date_time_between(start_date='-30d', end_date='now') if random.random() > 0.3 else None,
            created_at=fake.date_time_between(start_date='-1y', end_date='-30d'),
        )
        user.updated_at = user.created_at

        db.add(user)
        users.append(user)

    db.commit()
    print(f"✅ Created {len(users)} users (including {sum(1 for u in users if u.role == UserRole.ADMIN)} admins)")
    print(f"   📧 Default admin: admin@dooh.com / admin123")
    return users


def create_doohs(db, users, count=15):
    """Create fake DOOH displays"""
    print(f"📺 Creating {count} DOOH displays...")
    doohs = []

    locations = [
        "Centre Commercial", "Gare", "Aéroport", "Station Métro",
        "Place", "Avenue", "Boulevard", "Rue Principale"
    ]

    cities = [
        "Paris", "Lyon", "Marseille", "Toulouse", "Nice",
        "Nantes", "Bordeaux", "Lille", "Strasbourg", "Rennes"
    ]

    for _ in range(count):
        location = random.choice(locations)
        city = random.choice(cities)
        name = f"{location} {city} - {fake.street_name()}"

        creator = random.choice(users)
        created_date = fake.date_time_between(start_date=creator.created_at, end_date='now')

        dooh = Dooh(
            name=name,
            creator_id=creator.id,
            created_at=created_date,
        )
        dooh.updated_at = created_date

        db.add(dooh)
        doohs.append(dooh)

    db.commit()
    print(f"✅ Created {len(doohs)} DOOH displays")
    return doohs


def create_campaigns(db, users, doohs, count=25):
    """Create fake campaigns"""
    print(f"🎬 Creating {count} campaigns...")
    campaigns = []

    for i in range(count):
        # Use Picsum for random JPEG images (1920x1080)
        # Each campaign gets a unique random image
        asset_url = f"https://picsum.photos/1920/1080?random={i+1}"

        # Random duration between 5-20 secondsun
        duration = random.choice([5, 10, 15, 20])

        creator = random.choice(users)
        created_date = fake.date_time_between(start_date=creator.created_at, end_date='now')

        campaign = Campaign(
            asset_url=asset_url,
            duration=duration,
            creator_id=creator.id,
            created_at=created_date,
        )
        campaign.updated_at = created_date

        db.add(campaign)
        campaigns.append(campaign)

    db.commit()

    # Associate campaigns with random doohs with order
    print("🔗 Associating campaigns with DOOH displays...")
    total_associations = 0
    for campaign in campaigns:
        # Each campaign is associated with 1-5 random doohs
        num_associations = random.randint(1, min(5, len(doohs)))
        selected_doohs = random.sample(doohs, num_associations)

        for order, dooh in enumerate(selected_doohs):
            # Insert association with order
            stmt = insert(campaign_dooh_association).values(
                campaign_id=campaign.id,
                dooh_id=dooh.id,
                order=order  # Sequential order for each campaign
            )
            db.execute(stmt)
            total_associations += 1

    db.commit()
    print(f"✅ Created {len(campaigns)} campaigns with {total_associations} associations")
    return campaigns


def print_summary(users, doohs, campaigns, db):
    """Print seeding summary"""
    print("\n" + "="*60)
    print("📊 SEEDING SUMMARY")
    print("="*60)

    admin_count = sum(1 for u in users if u.role == UserRole.ADMIN)
    user_count = len(users) - admin_count

    print(f"👥 Users: {len(users)} total")
    print(f"   - Admins: {admin_count}")
    print(f"   - Regular users: {user_count}")
    print(f"   - With recent login: {sum(1 for u in users if u.last_connexion_date)}")

    print(f"\n📺 DOOH Displays: {len(doohs)}")

    print(f"\n🎬 Campaigns: {len(campaigns)}")
    print(f"   - With duration: {sum(1 for c in campaigns if c.duration)}")
    print(f"   - Without duration: {sum(1 for c in campaigns if not c.duration)}")

    # Count associations
    total_associations = sum(len(c.doohs) for c in campaigns)
    avg_associations = total_associations / len(campaigns) if campaigns else 0
    print(f"   - Total campaign-dooh associations: {total_associations}")
    print(f"   - Average associations per campaign: {avg_associations:.1f}")

    print("\n" + "="*60)
    print("✅ Database seeded successfully!")
    print("="*60)

    # Print sample data
    print("\n📝 Sample Data:")
    print("\nFirst Admin User:")
    admin = next((u for u in users if u.role == UserRole.ADMIN), None)
    if admin:
        print(f"   Email: {admin.email}")
        print(f"   Pseudo: {admin.pseudo}")
        print(f"   Role: {admin.role.value}")

    print("\nFirst DOOH Display:")
    if doohs:
        print(f"   Name: {doohs[0].name}")
        print(f"   Creator: {doohs[0].creator.pseudo}")

    print("\nFirst Campaign:")
    if campaigns:
        print(f"   Asset URL: {campaigns[0].asset_url}")
        print(f"   Duration: {campaigns[0].duration}s" if campaigns[0].duration else "   Duration: Not set")
        print(f"   Associated DOOHs: {len(campaigns[0].doohs)}")


def seed_database(clear_first=True, users_count=10, doohs_count=15, campaigns_count=25):
    """Main seeding function"""
    db = SessionLocal()

    try:
        print("\n" + "="*60)
        print("🌱 STARTING DATABASE SEEDING")
        print("="*60 + "\n")

        if clear_first:
            clear_database(db)
            print()

        users = create_users(db, users_count)
        print()

        doohs = create_doohs(db, users, doohs_count)
        print()

        campaigns = create_campaigns(db, users, doohs, campaigns_count)
        print()

        # Refresh all objects to get latest data
        for user in users:
            db.refresh(user)
        for dooh in doohs:
            db.refresh(dooh)
        for campaign in campaigns:
            db.refresh(campaign)

        print_summary(users, doohs, campaigns, db)

    except Exception as e:
        print(f"\n❌ Error during seeding: {str(e)}")
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == '__main__':
    # Parse command line arguments
    clear_first = '--no-clear' not in sys.argv

    # Custom counts if provided
    users_count = 10
    doohs_count = 15
    campaigns_count = 25

    for arg in sys.argv[1:]:
        if arg.startswith('--users='):
            users_count = int(arg.split('=')[1])
        elif arg.startswith('--doohs='):
            doohs_count = int(arg.split('=')[1])
        elif arg.startswith('--campaigns='):
            campaigns_count = int(arg.split('=')[1])

    seed_database(
        clear_first=clear_first,
        users_count=users_count,
        doohs_count=doohs_count,
        campaigns_count=campaigns_count
    )
