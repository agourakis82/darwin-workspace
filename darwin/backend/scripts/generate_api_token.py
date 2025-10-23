#!/usr/bin/env python3
"""
Generate a new DARWIN API token
"""
import secrets

def generate_api_token():
    """Generate a secure random API token"""
    return f"darwin_{secrets.token_urlsafe(32)}"

if __name__ == "__main__":
    token = generate_api_token()
    print(f"\nGenerated API Token:")
    print(f"{token}")
    print(f"\nAdd this token to:")
    print(f"1. ~/.config/claude-code/mcp_settings.json")
    print(f"2. ~/.config/Claude/claude_desktop_config.json")
    print(f"\nIn the env section as:")
    print(f'  "DARWIN_API_TOKEN": "{token}"')
    print()
