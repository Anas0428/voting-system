# 🗳️ Blockchain-Based Voting System

A secure, transparent blockchain-based voting system built with Python and Streamlit that simulates democratic elections with complete transparency and anonymity.

## 🌟 Features

### Core Functionality
- **Secure Voting**: Each user can vote only once for one of 5 delegates (D1-D5)
- **Age Verification**: Only users 18+ can cast votes
- **Anonymity**: User IDs are hashed while delegate choices remain public
- **Proof-of-Stake**: Validators selected using PoS consensus mechanism
- **Blockchain Integrity**: All votes stored as immutable blockchain transactions

### User Experience
- **Interactive Web Interface**: Clean Streamlit-based frontend
- **Real-time Results**: Live vote counting and visualization
- **Blockchain Explorer**: View blocks, transactions, and validator history
- **Admin Panel**: System management and testing tools

## 🏗️ System Architecture

```
├── app.py                 # Streamlit frontend interface
├── blockchain.py          # Core blockchain implementation
├── smart_contract.py      # Voting rules and validation
├── requirements.txt       # Python dependencies
├── test_voting_system.py  # Comprehensive test suite
└── README.md             # This documentation
```

### Component Details

#### **VotingSmartContract** (`smart_contract.py`)
- Manages 100 pre-generated users with random ages (16-65)
- Enforces voting rules: age 18+, single vote, valid delegates
- Provides anonymity through user ID hashing
- Tracks vote counts and statistics

#### **Blockchain** (`blockchain.py`)
- Implements proof-of-stake validator selection
- Creates immutable blocks containing vote transactions
- Validates blockchain integrity
- Manages transaction pool and block mining

#### **Streamlit Interface** (`app.py`)
- **Vote Tab**: User voting interface with form validation
- **Results Tab**: Real-time charts and statistics
- **Blockchain Tab**: Block explorer and validator history
- **Admin Tab**: System controls and edge case testing

## 🚀 Getting Started

### Installation

1. **Clone or download the project files**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

4. **Access the interface**: Open http://localhost:8501 in your browser

### Testing

Run the comprehensive test suite:
```bash
python test_voting_system.py
```

## 📋 Usage Guide

### Casting a Vote
1. Navigate to the **Vote** tab
2. Enter your User ID (1-100)
3. Confirm your age (must be 18+)
4. Select a delegate (D1-D5)
5. Submit your vote

### Viewing Results
1. Go to the **Results** tab
2. View real-time vote counts
3. See distribution charts and winner announcements

### Exploring the Blockchain
1. Visit the **Blockchain** tab
2. Browse blocks and transactions
3. Examine validator selection history
4. Verify blockchain integrity

### System Administration
1. Access the **Admin** tab
2. Test edge cases (underage, duplicates, invalid delegates)
3. View vote history logs
4. Reset the system if needed

## 🔒 Security Features

### Voting Integrity
- **Single Vote Rule**: Each user can vote only once
- **Age Verification**: Only eligible voters (18+) can participate
- **Delegate Validation**: Only valid delegates (D1-D5) accepted

### Privacy Protection
- **Hashed User IDs**: Original user identities are anonymized
- **Public Delegate Choices**: Voting patterns remain transparent
- **Immutable Records**: Votes cannot be altered once recorded

### Blockchain Security
- **Hash Verification**: Each block cryptographically linked to previous
- **Validator Selection**: Proof-of-Stake prevents centralization
- **Integrity Checking**: Continuous blockchain validation

## 🧪 Edge Case Testing

The system handles multiple edge cases:

### Automated Test Cases
- **Underage Voters**: Rejects voters under 18
- **Duplicate Votes**: Prevents multiple votes from same user
- **Invalid Delegates**: Blocks votes for non-existent delegates
- **User Anonymity**: Verifies ID hashing implementation
- **PoS Validation**: Tests validator selection mechanism
- **Blockchain Integrity**: Validates chain consistency
- **Vote Counting**: Ensures accurate result tabulation

### Manual Testing (Admin Tab)
- Test underage voter scenario
- Test invalid delegate selection
- Test duplicate vote prevention
- Real-time validation feedback

## 📊 System Statistics

The system tracks comprehensive metrics:
- **User Statistics**: Total users, eligible voters, turnout
- **Blockchain Metrics**: Blocks, transactions, validators
- **Vote Results**: Delegate counts, percentages, winners
- **System Health**: Chain validity, pending transactions

## 🛠️ Technical Implementation

### Dependencies
- **Streamlit**: Web interface framework
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive charts and visualizations
- **Hashlib**: Cryptographic hashing functions

### Key Algorithms
- **SHA-256**: Cryptographic hashing for anonymity and integrity
- **Proof-of-Stake**: Validator selection based on user age weights
- **Block Linking**: Each block references previous block's hash
- **Transaction Validation**: Multi-layer vote verification

## 🎯 Demo Scenarios

### Basic Voting Flow
1. User enters ID "25" and age "22"
2. Selects delegate "D3"
3. System hashes user ID for anonymity
4. Creates transaction and mines block
5. Updates vote counts and blockchain

### Edge Case Handling
1. User "15" (age 16) tries to vote → **Rejected: Underage**
2. User "25" votes again → **Rejected: Already voted**
3. User votes for "D6" → **Rejected: Invalid delegate**

## 🔄 System Reset

To reset the entire system:
1. Go to Admin tab
2. Click "Reset System" 
3. Confirm reset action
4. All votes, blocks, and history cleared
5. New 100 users generated with random ages

## 📈 Future Enhancements

Potential improvements for production deployment:
- Multi-signature transaction validation
- Advanced cryptographic privacy (zero-knowledge proofs)
- Distributed node network
- Mobile application interface
- Integration with identity verification systems
- Scalable consensus mechanisms (PoS improvements)

## 🤝 Contributing

This is a demonstration system showcasing blockchain voting concepts. Feel free to extend or modify for educational purposes.

---

**🔐 Secure • 🌐 Transparent • 🗳️ Democratic**

*Building trust in digital democracy through blockchain technology*
