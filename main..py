#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import time
from web3 import Web3
from eth_abi import decode
import os
from colorama import init, Fore, Style

init(autoreset=True)

CONTRACT_ADDRESS = "0x87baa1694381ae3ecae2660d97fe60404080eb64"
LINEA_RPC_URL = "https://rpc.linea.build"
WALLETS_FILE = "wallets.txt"

ABI = [
    {
        "inputs": [{"internalType": "address", "name": "_account", "type": "address"}],
        "name": "calculateAllocation",
        "outputs": [{"internalType": "uint256", "name": "tokenAllocation", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    }
]

def connect_to_linea():
    try:
        w3 = Web3(Web3.HTTPProvider(LINEA_RPC_URL))
        if w3.is_connected():
            return w3
        else:
            print(f"{Fore.RED}❌ Failed to connect to Linea{Style.RESET_ALL}")
            return None
    except Exception as e:
        print(f"{Fore.RED}❌ Connection error: {e}{Style.RESET_ALL}")
        return None

def read_wallets_from_file(filename):
    wallets = []
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            for line_num, line in enumerate(file, 1):
                line = line.strip()
                if line and not line.startswith('#'):
                    if Web3.is_address(line):
                        wallets.append(line.lower())
                    else:
                        print(f"{Fore.YELLOW}⚠️  Invalid address in line {line_num}: {line}{Style.RESET_ALL}")
        return wallets
    except FileNotFoundError:
        print(f"{Fore.RED}❌ File {filename} not found{Style.RESET_ALL}")
        return []
    except Exception as e:
        print(f"{Fore.RED}❌ File reading error: {e}{Style.RESET_ALL}")
        return []

def format_allocation(amount_wei):
    amount_tokens = amount_wei / (10 ** 18)
    return f"{amount_tokens:,.6f}"

def check_allocation(w3, contract, wallet_address):
    try:
        checksum_address = Web3.to_checksum_address(wallet_address)
        result = contract.functions.calculateAllocation(checksum_address).call()
        return result
    except Exception as e:
        print(f"{Fore.RED}❌ Error checking address {wallet_address}: {e}{Style.RESET_ALL}")
        return None

def main():
    print(f"{Fore.MAGENTA} Linea Airdrop Checker{Style.RESET_ALL}")
    print("=" * 60)
    
    w3 = connect_to_linea()
    if not w3:
        return
    
    contract = w3.eth.contract(address=Web3.to_checksum_address(CONTRACT_ADDRESS), abi=ABI)
    print(f"{Fore.CYAN}📋 Contract: {CONTRACT_ADDRESS}{Style.RESET_ALL}")
    
    wallets = read_wallets_from_file(WALLETS_FILE)
    if not wallets:
        print(f"{Fore.RED}❌ No addresses to check{Style.RESET_ALL}")
        return
    
    print(f"{Fore.CYAN}📁 Found {len(wallets)} addresses in {WALLETS_FILE}{Style.RESET_ALL}")
    print("=" * 60)
    
    results = []
    total_allocation = 0
    eligible_count = 0
    
    for i, wallet in enumerate(wallets, 1):
        print(f"{Fore.CYAN}[{i}/{len(wallets)}]{Style.RESET_ALL} ", end="")
        allocation = check_allocation(w3, contract, wallet)
        
        if allocation is not None:
            formatted_allocation = format_allocation(allocation)
            
            if allocation > 0:
                eligible_count += 1
                total_allocation += allocation
                print(f"{Fore.BLUE}{wallet}{Style.RESET_ALL} - {Fore.GREEN}{formatted_allocation} $LINEA{Style.RESET_ALL}")
                
                result = {
                    "address": wallet,
                    "allocation_wei": allocation,
                    "allocation_formatted": formatted_allocation,
                    "eligible": True
                }
                results.append(result)
            else:
                print(f"{Fore.BLUE}{wallet}{Style.RESET_ALL} - {Fore.RED}NOT eligible{Style.RESET_ALL}")
                
                result = {
                    "address": wallet,
                    "allocation_wei": allocation,
                    "allocation_formatted": formatted_allocation,
                    "eligible": False
                }
                results.append(result)
        else:
            print(f"{Fore.BLUE}{wallet}{Style.RESET_ALL} - {Fore.RED}❌ Failed to get allocation{Style.RESET_ALL}")
        
        time.sleep(0.1)
    
    print("=" * 60)
    print(f"{Fore.MAGENTA}📊 STATISTICS:{Style.RESET_ALL}")
    print("=" * 60)
    
    print(f"{Fore.CYAN}📈 Total wallets checked: {len(wallets)}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}✅ Eligible wallets: {eligible_count}{Style.RESET_ALL}")
    print(f"{Fore.RED}❌ Non-eligible wallets: {len(wallets) - eligible_count}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}💰 Total allocation: {format_allocation(total_allocation)} $LINEA{Style.RESET_ALL}")
    
    print("=" * 60)
    print(f"{Fore.MAGENTA}📋 DETAILED RESULTS:{Style.RESET_ALL}")
    print("=" * 60)
    
    for result in results:
        if result['eligible']:
            print(f"{Fore.BLUE}📍 {result['address']}{Style.RESET_ALL} - {Fore.GREEN}{result['allocation_formatted']} $LINEA{Style.RESET_ALL}")
        else:
            print(f"{Fore.BLUE}📍 {result['address']}{Style.RESET_ALL} - {Fore.RED}NOT eligible{Style.RESET_ALL}")
    
    print("=" * 60)
    
    output_file = "allocations_results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            "total_allocation_wei": total_allocation,
            "total_allocation_formatted": format_allocation(total_allocation),
            "addresses_checked": len(wallets),
            "eligible_addresses": eligible_count,
            "non_eligible_addresses": len(wallets) - eligible_count,
            "results": results
        }, f, indent=2, ensure_ascii=False)
    
    print(f"{Fore.GREEN}💾 Results saved to file: {output_file}{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
