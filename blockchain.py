import hashlib
import json
import time
import random
from datetime import datetime
from smart_contract import VotingSmartContract

def sha256(data):
    """Hash function for blockchain operations"""
    return hashlib.sha256(str(data).encode()).hexdigest()

class VoteTransaction:
    def __init__(self, voter_hash, delegate, user_id=None):
        self.voter_hash = voter_hash  # Hashed user ID for anonymity
        self.delegate = delegate
        self.timestamp = time.time()
        self.user_id = user_id  # Original user ID (for internal validation)
        
    def to_dict(self):
        return {
            'voter_hash': self.voter_hash,
            'delegate': self.delegate,
            'timestamp': self.timestamp,
            'formatted_time': datetime.fromtimestamp(self.timestamp).strftime('%Y-%m-%d %H:%M:%S')
        }
        
    def __str__(self):
        return json.dumps(self.to_dict(), sort_keys=True)

class Block:
    def __init__(self, index, prev_hash, transactions, validator, contract):
        self.index = index
        self.timestamp = time.time()
        self.transactions = transactions
        self.previous_hash = prev_hash
        self.validator = validator
        self.contract_snapshot = json.dumps(sorted(list(contract.voted)))
        self.hash = self.compute_hash()
        
    def compute_hash(self):
        """Compute block hash based on all block data"""
        tx_str = ''.join(str(tx) for tx in self.transactions)
        block_string = f"{self.index}{self.timestamp}{tx_str}{self.previous_hash}{self.validator}{self.contract_snapshot}"
        return sha256(block_string)
        
    def to_dict(self):
        """Convert block to dictionary for display"""
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'formatted_time': datetime.fromtimestamp(self.timestamp).strftime('%Y-%m-%d %H:%M:%S'),
            'transactions': [tx.to_dict() for tx in self.transactions],
            'previous_hash': self.previous_hash,
            'validator': self.validator,
            'hash': self.hash,
            'transaction_count': len(self.transactions)
        }

class Blockchain:
    def __init__(self, contract):
        self.chain = []
        self.contract = contract
        self.pending_transactions = []
        self.validators_history = []  # Track validator selection history
        self.create_genesis_block()
        
    def create_genesis_block(self):
        """Create the first block in the blockchain"""
        genesis_block = Block(0, '0', [], 'genesis', self.contract)
        self.chain.append(genesis_block)
        
    def select_validator(self):
        """Select validator using Proof-of-Stake (PoS) method"""
        # Get eligible users who haven't voted yet
        eligible_validators = [
            uid for uid in self.contract.eligible_users.keys() 
            if uid not in self.contract.voted and self.contract.eligible_users[uid] >= 18
        ]
        
        if not eligible_validators:
            return "system_validator"  # Fallback if no eligible validators
            
        # Simple PoS: weight selection by user age (older users have higher stake)
        weights = [self.contract.eligible_users[uid] for uid in eligible_validators]
        validator = random.choices(eligible_validators, weights=weights)[0]
        
        self.validators_history.append({
            'validator': validator,
            'timestamp': time.time(),
            'eligible_count': len(eligible_validators)
        })
        
        return validator
        
    def add_transaction(self, user_id, delegate):
        """Add a transaction to pending transactions"""
        # Validate the vote
        is_valid, message = self.contract.can_vote(user_id, delegate)
        if not is_valid:
            raise ValueError(message)
            
        # Hash the user ID for anonymity
        voter_hash = self.contract.hash_user_id(user_id)
        transaction = VoteTransaction(voter_hash, delegate, user_id)
        self.pending_transactions.append(transaction)
        
        return transaction
        
    def mine_block(self):
        """Mine a new block with pending transactions"""
        if not self.pending_transactions:
            raise ValueError("No pending transactions to mine")
            
        # Validate all pending transactions
        valid_transactions = []
        for tx in self.pending_transactions:
            is_valid, _ = self.contract.can_vote(tx.user_id, tx.delegate)
            if is_valid:
                valid_transactions.append(tx)
                self.contract.mark_voted(tx.user_id, tx.delegate)
                
        if not valid_transactions:
            raise ValueError("No valid transactions to mine")
            
        # Select validator
        validator = self.select_validator()
        
        # Create new block
        new_block = Block(
            index=len(self.chain),
            prev_hash=self.chain[-1].hash,
            transactions=valid_transactions,
            validator=validator,
            contract=self.contract
        )
        
        self.chain.append(new_block)
        self.pending_transactions = []  # Clear pending transactions
        
        return new_block
        
    def is_chain_valid(self):
        """Validate the blockchain integrity"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            # Check if current block's hash is valid
            if current_block.hash != current_block.compute_hash():
                return False
                
            # Check if previous hash matches
            if current_block.previous_hash != previous_block.hash:
                return False
                
        return True
        
    def get_blockchain_stats(self):
        """Get comprehensive blockchain statistics"""
        total_blocks = len(self.chain)
        total_transactions = sum(len(block.transactions) for block in self.chain)
        unique_validators = len(set(block.validator for block in self.chain if block.validator != 'genesis'))
        
        return {
            'total_blocks': total_blocks,
            'total_transactions': total_transactions,
            'unique_validators': unique_validators,
            'pending_transactions': len(self.pending_transactions),
            'is_valid': self.is_chain_valid(),
            'latest_block_hash': self.chain[-1].hash[:16] + '...' if self.chain else 'None'
        }
        
    def get_block_details(self, index):
        """Get detailed information about a specific block"""
        if 0 <= index < len(self.chain):
            return self.chain[index].to_dict()
        return None
