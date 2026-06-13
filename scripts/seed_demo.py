from src.data.generator import generate_all_data
from src.data.models import UserProfile, Product


def main():
    print("Seeding demo data...")

    users_path, products_path, events_path = generate_all_data(
        n_users=100,
        n_products=500,
        n_sessions=2000,
        seed=42,
    )

    print(f"  Users:     {users_path}")
    print(f"  Products:  {products_path}")
    print(f"  Events:    {events_path}")
    print("Demo data ready!")


if __name__ == "__main__":
    main()
