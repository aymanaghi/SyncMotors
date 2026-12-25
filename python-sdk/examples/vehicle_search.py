"""Run after installing the SDK and configuring the documented API settings."""
import json
from syncmotors import SyncMotorsClient


def main():
    client = SyncMotorsClient.from_env()
    print(json.dumps(client.search_vehicles(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
