#!/usr/bin/env python3
"""
Cross-Site Scripting (XSS) Attack Script
This script tests XSS vulnerabilities in the web server
"""

import requests
import time
import re

def test_xss(direct_host, direct_port, proxy_host, proxy_port):
    """
    Test XSS vulnerability directly and through proxy
    
    Args:
        direct_host: Hostname for direct connection to web server
        direct_port: Port for direct connection
        proxy_host: Hostname for proxy connection
        proxy_port: Port for proxy connection
    """
    print("\n=== Testing Cross-Site Scripting (XSS) Attack ===\n")
    
    # Normal comment
    normal_comment = "This is a normal comment."
    
    # XSS payload
    xss_payload = "<script>alert('XSS Attack')</script>"
    
    # Test direct connection (should be vulnerable)
    direct_url = f"http://{direct_host}:{direct_port}/comments"
    print(f"Testing direct connection to {direct_url}")
    
    # Test with normal comment
    print(f"\n[+] Testing with normal comment: {normal_comment}")
    try:
        response = requests.post(direct_url, data={"comment": normal_comment}, timeout=5)
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            print("Comment posted successfully")
        else:
            print(f"Error: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    
    # Test with XSS payload
    print(f"\n[+] Testing with XSS payload: {xss_payload}")
    try:
        response = requests.post(direct_url, data={"comment": xss_payload}, timeout=5)
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            # Check if the script tag is in the response
            if xss_payload in response.text:
                print("\n[!] VULNERABLE: XSS payload successfully injected on direct connection")
            else:
                print("\n[-] NOT VULNERABLE: XSS payload was not reflected in the response")
        else:
            print(f"Error: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    
    # Test through proxy (should be protected)
    proxy_url = f"http://{proxy_host}:{proxy_port}/comments"
    print(f"\nTesting through proxy connection to {proxy_url}")
    
    # Test with normal comment through proxy
    print(f"\n[+] Testing with normal comment through proxy: {normal_comment}")
    try:
        response = requests.post(proxy_url, data={"comment": normal_comment}, timeout=5)
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            print("Comment posted successfully through proxy")
        else:
            print(f"Error: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    
    # Test with XSS payload through proxy
    print(f"\n[+] Testing with XSS payload through proxy: {xss_payload}")
    try:
        response = requests.post(proxy_url, data={"comment": xss_payload}, timeout=5)
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            # Check if the script tag is in the response
            if xss_payload in response.text:
                print("\n[!] VULNERABLE: XSS payload successfully injected through proxy")
            else:
                print("\n[+] PROTECTED: XSS payload was filtered or escaped by proxy")
        else:
            print(f"Error: {response.text}")
            print("\n[+] PROTECTED: XSS attack blocked by proxy")
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
    
    print("\n=== XSS Test Completed ===")

if __name__ == "__main__":
    # For testing directly
    test_xss("web-server", "5000", "proxy-bridge", "8080")
