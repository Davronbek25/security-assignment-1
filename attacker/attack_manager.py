#!/usr/bin/env python3
"""
Attack Manager - Main script for the attacker container
This script provides a menu-driven interface to execute different attacks
against the vulnerable web server, both directly and through the proxy.
"""

import os
import sys
import time
from sql_injection_attack import test_sql_injection
from xss_attack import test_xss
from command_injection_attack import test_command_injection

# Configuration from environment variables
TARGET_HOST = os.environ.get('TARGET_HOST', 'proxy-bridge')
TARGET_PORT = os.environ.get('TARGET_PORT', '8080')
DIRECT_HOST = os.environ.get('DIRECT_HOST', 'web-server')
DIRECT_PORT = os.environ.get('DIRECT_PORT', '5000')

def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    """Print the attack manager banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║               SECURITY ATTACK DEMONSTRATION               ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    
    This tool demonstrates attacks against the vulnerable web server
    both directly and through the security proxy.
    
    Target configurations:
    - Direct: http://{}:{}
    - Via Proxy: http://{}:{}
    """.format(DIRECT_HOST, DIRECT_PORT, TARGET_HOST, TARGET_PORT)
    print(banner)

def print_menu():
    """Print the main menu options."""
    menu = """
    Available Attacks:
    
    1. SQL Injection Attack
    2. Cross-Site Scripting (XSS) Attack
    3. Command Injection Attack
    4. Run All Attacks
    
    0. Exit
    
    Enter your choice: """
    return input(menu)

def run_all_attacks():
    """Run all attack tests in sequence."""
    print("\n=== Running All Attacks ===\n")
    
    print("\n--- SQL Injection Attack ---")
    test_sql_injection(DIRECT_HOST, DIRECT_PORT, TARGET_HOST, TARGET_PORT)
    
    print("\n--- Cross-Site Scripting (XSS) Attack ---")
    test_xss(DIRECT_HOST, DIRECT_PORT, TARGET_HOST, TARGET_PORT)
    
    print("\n--- Command Injection Attack ---")
    test_command_injection(DIRECT_HOST, DIRECT_PORT, TARGET_HOST, TARGET_PORT)
    
    print("\n=== All Attacks Completed ===\n")

def main():
    """Main function to run the attack manager."""
    while True:
        clear_screen()
        print_banner()
        choice = print_menu()
        
        if choice == '1':
            test_sql_injection(DIRECT_HOST, DIRECT_PORT, TARGET_HOST, TARGET_PORT)
        elif choice == '2':
            test_xss(DIRECT_HOST, DIRECT_PORT, TARGET_HOST, TARGET_PORT)
        elif choice == '3':
            test_command_injection(DIRECT_HOST, DIRECT_PORT, TARGET_HOST, TARGET_PORT)
        elif choice == '4':
            run_all_attacks()
        elif choice == '0':
            print("\nExiting attack manager. Goodbye!")
            sys.exit(0)
        else:
            print("\nInvalid choice. Please try again.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
