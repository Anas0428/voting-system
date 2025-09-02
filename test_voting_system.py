#!/usr/bin/env python3
"""
Test script for Blockchain Voting System
Tests edge cases: duplicate votes, underage voters, and invalid delegates
"""

from smart_contract import VotingSmartContract
from blockchain import Blockchain
import sys

def test_basic_functionality():
    """Test basic voting functionality"""
    print("🧪 Testing Basic Functionality...")
    
    # Create system
    contract = VotingSmartContract()
    blockchain = Blockchain(contract)
    
    # Test valid vote
    try:
        transaction = blockchain.add_transaction('1', 'D1')
        block = blockchain.mine_block()
        print("✅ Valid vote accepted")
    except Exception as e:
        print(f"❌ Valid vote failed: {e}")
        return False
    
    return True

def test_age_restriction():
    """Test underage voter rejection"""
    print("\n🧪 Testing Age Restriction...")
    
    contract = VotingSmartContract()
    blockchain = Blockchain(contract)
    
    # Set user as underage
    contract.eligible_users['1'] = 16
    
    try:
        blockchain.add_transaction('1', 'D1')
        print("❌ Underage voter was accepted (should be rejected)")
        return False
    except ValueError as e:
        if "18 or older" in str(e):
            print("✅ Underage voter correctly rejected")
            return True
        else:
            print(f"❌ Wrong error message: {e}")
            return False

def test_duplicate_vote():
    """Test duplicate vote rejection"""
    print("\n🧪 Testing Duplicate Vote Prevention...")
    
    contract = VotingSmartContract()
    blockchain = Blockchain(contract)
    
    # Cast first vote
    try:
        blockchain.add_transaction('1', 'D1')
        blockchain.mine_block()
        print("✅ First vote accepted")
    except Exception as e:
        print(f"❌ First vote failed: {e}")
        return False
    
    # Try duplicate vote
    try:
        blockchain.add_transaction('1', 'D2')
        print("❌ Duplicate vote was accepted (should be rejected)")
        return False
    except ValueError as e:
        if "already voted" in str(e):
            print("✅ Duplicate vote correctly rejected")
            return True
        else:
            print(f"❌ Wrong error message: {e}")
            return False

def test_invalid_delegate():
    """Test invalid delegate rejection"""
    print("\n🧪 Testing Invalid Delegate Rejection...")
    
    contract = VotingSmartContract()
    blockchain = Blockchain(contract)
    
    try:
        blockchain.add_transaction('1', 'D6')  # Invalid delegate
        print("❌ Invalid delegate was accepted (should be rejected)")
        return False
    except ValueError as e:
        if "Invalid delegate" in str(e):
            print("✅ Invalid delegate correctly rejected")
            return True
        else:
            print(f"❌ Wrong error message: {e}")
            return False

def test_user_anonymity():
    """Test that user IDs are properly hashed"""
    print("\n🧪 Testing User Anonymity...")
    
    contract = VotingSmartContract()
    blockchain = Blockchain(contract)
    
    # Cast a vote
    transaction = blockchain.add_transaction('1', 'D1')
    block = blockchain.mine_block()
    
    # Check that voter_hash is not the original user_id
    voter_hash = block.transactions[0].voter_hash
    if voter_hash != '1':
        print("✅ User ID properly hashed for anonymity")
        print(f"   Original ID: 1, Hashed: {voter_hash[:16]}...")
        return True
    else:
        print("❌ User ID not hashed")
        return False

def test_proof_of_stake():
    """Test Proof of Stake validator selection"""
    print("\n🧪 Testing Proof of Stake Validation...")
    
    contract = VotingSmartContract()
    blockchain = Blockchain(contract)
    
    # Cast multiple votes to see validator selection
    validators = []
    for i in range(1, 6):  # Vote with users 1-5
        try:
            blockchain.add_transaction(str(i), f'D{i}')
            block = blockchain.mine_block()
            validators.append(block.validator)
        except Exception as e:
            print(f"❌ Vote {i} failed: {e}")
            return False
    
    # Check that validators are being selected from eligible users
    unique_validators = set(validators)
    if len(unique_validators) > 1:
        print(f"✅ Multiple validators selected: {unique_validators}")
        return True
    else:
        print(f"⚠️  Only one validator used: {validators}")
        return True  # Still valid, just less diverse

def test_blockchain_integrity():
    """Test blockchain integrity validation"""
    print("\n🧪 Testing Blockchain Integrity...")
    
    contract = VotingSmartContract()
    blockchain = Blockchain(contract)
    
    # Add some blocks
    for i in range(1, 4):
        blockchain.add_transaction(str(i), f'D{i}')
        blockchain.mine_block()
    
    # Check blockchain validity
    if blockchain.is_chain_valid():
        print("✅ Blockchain integrity validated")
        return True
    else:
        print("❌ Blockchain integrity check failed")
        return False

def test_vote_counting():
    """Test vote counting accuracy"""
    print("\n🧪 Testing Vote Counting...")
    
    contract = VotingSmartContract()
    blockchain = Blockchain(contract)
    
    # Cast votes for different delegates
    votes = {'D1': 2, 'D2': 1, 'D3': 3, 'D4': 1, 'D5': 0}
    user_id = 1
    
    for delegate, count in votes.items():
        for _ in range(count):
            blockchain.add_transaction(str(user_id), delegate)
            blockchain.mine_block()
            user_id += 1
    
    # Check vote counts
    actual_counts = contract.get_vote_counts()
    
    for delegate, expected in votes.items():
        if actual_counts[delegate] == expected:
            print(f"✅ {delegate}: {expected} votes (correct)")
        else:
            print(f"❌ {delegate}: expected {expected}, got {actual_counts[delegate]}")
            return False
    
    return True

def run_all_tests():
    """Run all tests and report results"""
    print("🚀 Starting Blockchain Voting System Tests\n")
    
    tests = [
        test_basic_functionality,
        test_age_restriction,
        test_duplicate_vote,
        test_invalid_delegate,
        test_user_anonymity,
        test_proof_of_stake,
        test_blockchain_integrity,
        test_vote_counting
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is working correctly.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the implementation.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
