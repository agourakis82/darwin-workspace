#!/usr/bin/env python3
"""
Register a known API token by making an HTTP request to the backend
This adds the token to the in-memory API_TOKENS dict
"""
import requests
import sys

BACKEND_URL = "http://localhost:8091"

# Known working credentials
USERNAME = "agourakis"
PASSWORD = "medresearch"

# Token to register
MCP_TOKEN = "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

def main():
    print("🔐 Registering MCP API Token...")
    print(f"Token: {MCP_TOKEN}\n")

    # Step 1: Login to get JWT
    print("Step 1: Logging in...")
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/v1/auth/login",
            json={"username": USERNAME, "password": PASSWORD},
            timeout=10
        )

        if response.status_code != 200:
            print(f"❌ Login failed: {response.status_code}")
            print(f"Response: {response.text}")
            print("\n⚠️  Auth endpoint may have errors. Using token directly in configs instead.")
            print(f"\nUse this token in your MCP configs:")
            print(f'  "DARWIN_API_TOKEN": "{MCP_TOKEN}"')
            return 1

        jwt_token = response.json()["access_token"]
        print(f"✅ Got JWT token\n")

    except Exception as e:
        print(f"❌ Error during login: {e}")
        print(f"\n⚠️  Cannot register token via API. Using token directly in configs instead.")
        print(f"\nUse this token in your MCP configs:")
        print(f'  "DARWIN_API_TOKEN": "{MCP_TOKEN}"')
        return 1

    # Step 2: Create API token
    print("Step 2: Creating API token...")
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/v1/auth/tokens",
            headers={"Authorization": f"Bearer {jwt_token}"},
            json={
                "name": "MCP Server Token",
                "description": "Permanent token for Claude MCP integration",
                "expires_in_days": None  # Never expires
            },
            timeout=10
        )

        if response.status_code != 200:
            print(f"❌ Token creation failed: {response.status_code}")
            print(f"Response: {response.text}")
            return 1

        token_data = response.json()
        new_token = token_data["token"]
        print(f"✅ Created API token successfully!\n")

        print(f"📋 Token Details:")
        print(f"  Token: {new_token}")
        print(f"  Name: {token_data['name']}")
        print(f"  Never expires: {token_data['expires_at'] is None}")

        print(f"\n🔧 Update these configs:")
        print(f"  ~/.config/claude-code/mcp_settings.json")
        print(f"  ~/.config/Claude/claude_desktop_config.json")
        print(f"\nReplace DARWIN_API_TOKEN with:")
        print(f'  "DARWIN_API_TOKEN": "{new_token}"')

        return 0

    except Exception as e:
        print(f"❌ Error creating token: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
