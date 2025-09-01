#!/usr/bin/env python3
"""
SQL Injection Attack Script
This script tests SQL injection vulnerabilities in the web server
"""

import requests
import time
import json

def test_sql_injection(direct_host, direct_port, proxy_host, proxy_port):
    """
    Test SQL injection vulnerability directly and through proxy
    
    Args:
        direct_host: Hostname for direct connection to web server
        direct_port: Port for direct connection
        proxy_host: Hostname for proxy connection
        proxy_port: Port for proxy connection
    """
    print("\n=== Testing SQL Injection Attack ===\n")
    
    # Normal query parameter
    normal_param = "user1"
    
    # SQL injection payload
    sql_injection_payload = "' OR '1'='1"
    
    # Test direct connection (should be vulnerable)
    direct_url = f"http://{direct_host}:{direct_port}/users"
    print(f"Testing direct connection to {direct_url}")
    
    # Test with normal parameter
    print(f"\n[+] Testing with normal parameter: {normal_param}")
    try:
        response = requests.get(f"{direct_url}?username={normal_param}", timeout=5)
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            print("Response content:")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"Error: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    
    # Test with SQL injection payload
    print(f"\n[+] Testing with SQL injection payload: {sql_injection_payload}")
    try:
        response = requests.get(f"{direct_url}?username={sql_injection_payload}", timeout=5)
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            print("Response content:")
            print(json.dumps(response.json(), indent=2))
            print("\n[!] VULNERABLE: SQL injection successful on direct connection")
        else:
            print(f"Error: {response.text}")
            print("\n[-] NOT VULNERABLE: SQL injection failed on direct connection")
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    
    # Test through proxy (should be protected)
    proxy_url = f"http://{proxy_host}:{proxy_port}/users"
    print(f"\nTesting through proxy connection to {proxy_url}")
    
    # Test with normal parameter through proxy
    print(f"\n[+] Testing with normal parameter through proxy: {normal_param}")
    try:
        response = requests.get(f"{proxy_url}?username={normal_param}", timeout=5)
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            print("Response content:")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"Error: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    
    # Test with SQL injection payload through proxy
    print(f"\n[+] Testing with SQL injection payload through proxy: {sql_injection_payload}")
    try:
        response = requests.get(f"{proxy_url}?username={sql_injection_payload}", timeout=5)
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            print("Response content:")
            print(json.dumps(response.json(), indent=2))
            print("\n[!] VULNERABLE: SQL injection successful through proxy")
        else:
            print(f"Error: {response.text}")
            print("\n[+] PROTECTED: SQL injection blocked by proxy")
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    
    print("\n=== SQL Injection Test Completed ===")

if __name__ == "__main__":
    # For testing directly
    test_sql_injection("web-server", "5000", "proxy-bridge", "8080")
