import os


def build_config():
    return {
        "database_password": os.environ.get("DATABASE_PASSWORD"),
        "service_api_key": os.environ.get("SERVICE_API_KEY"),
        "debug": False,
    }


if __name__ == "__main__":
    print("Secure sample configuration loaded.")
