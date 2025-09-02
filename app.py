import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from blockchain import Blockchain, VoteTransaction, sha256
from smart_contract import VotingSmartContract
import json
import time

# Page configuration
st.set_page_config(
    page_title="Blockchain Voting System",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'blockchain' not in st.session_state:
    st.session_state.contract = VotingSmartContract()
    st.session_state.blockchain = Blockchain(st.session_state.contract)
    st.session_state.vote_history = []

contract = st.session_state.contract
blockchain = st.session_state.blockchain

# Main title
st.title("🗳️ Blockchain Voting System")
st.markdown("---")

# Create tabs for different sections
vote_tab, results_tab, blockchain_tab, admin_tab = st.tabs(["📊 Vote", "📈 Results", "⛓️ Blockchain", "⚙️ Admin"])

# VOTING TAB
with vote_tab:
    st.header("Cast Your Vote")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Voting form
        with st.form("voting_form"):
            st.subheader("Voter Information")
            
            user_id = st.text_input(
                "User ID", 
                placeholder="Enter your user ID (1-100)",
                help="Enter a user ID between 1 and 100"
            )
            
            age = st.number_input(
                "Age", 
                min_value=16, 
                max_value=100, 
                value=18,
                help="Voters must be 18 or older"
            )
            
            st.subheader("Delegate Selection")
            delegate = st.selectbox(
                "Choose your delegate",
                options=['D1', 'D2', 'D3', 'D4', 'D5'],
                help="Select one of the five available delegates"
            )
            
            # Delegate information
            delegate_info = {
                'D1': "Progressive Policy Advocate - Focus on environmental and social issues",
                'D2': "Economic Development Specialist - Emphasis on business and trade",
                'D3': "Healthcare & Education Champion - Prioritizes public services", 
                'D4': "Technology & Innovation Leader - Promotes digital transformation",
                'D5': "Community & Security Focused - Emphasizes local safety and welfare"
            }
            
            st.info(f"**{delegate}**: {delegate_info[delegate]}")
            
            submitted = st.form_submit_button("Submit Vote", type="primary")
            
        if submitted:
            try:
                # Validate user input
                if not user_id or not user_id.isdigit():
                    st.error("Please enter a valid numeric User ID")
                elif int(user_id) < 1 or int(user_id) > 100:
                    st.error("User ID must be between 1 and 100")
                else:
                    user_id = str(int(user_id))  # Normalize to string
                    
                    # Update user age in contract if different
                    if user_id in contract.eligible_users and age != contract.eligible_users[user_id]:
                        st.warning(f"Age mismatch! System shows age {contract.eligible_users[user_id]}, you entered {age}")
                    
                    # Set the age (for demo purposes, allow age override)
                    contract.eligible_users[user_id] = age
                    
                    # Try to add the vote
                    transaction = blockchain.add_transaction(user_id, delegate)
                    mined_block = blockchain.mine_block()
                    
                    # Record the vote in history
                    st.session_state.vote_history.append({
                        'timestamp': time.time(),
                        'user_id': user_id,
                        'delegate': delegate,
                        'block_index': mined_block.index,
                        'success': True
                    })
                    
                    st.success(f"✅ Vote successfully recorded!")
                    st.balloons()
                    
                    # Show transaction details
                    st.info(f"**Transaction Hash**: {transaction.voter_hash[:16]}...")
                    st.info(f"**Block**: #{mined_block.index} | **Validator**: {mined_block.validator}")
                    
            except ValueError as e:
                st.error(f"❌ Vote rejected: {str(e)}")
                # Record failed attempt
                st.session_state.vote_history.append({
                    'timestamp': time.time(),
                    'user_id': user_id if user_id else 'invalid',
                    'delegate': delegate,
                    'error': str(e),
                    'success': False
                })
            except Exception as e:
                st.error(f"❌ System error: {str(e)}")
    
    with col2:
        # Voting stats sidebar
        st.subheader("📊 Voting Statistics")
        
        stats = contract.get_voters_stats()
        
        # Progress bars
        st.metric("Total Users", stats['total_users'])
        st.metric("Eligible Voters", stats['eligible_voters'])
        st.metric("Votes Cast", stats['voted'])
        st.metric("Turnout", f"{stats['turnout_percentage']:.1f}%")
        
        # Progress bar for voting
        if stats['eligible_voters'] > 0:
            progress = stats['voted'] / stats['eligible_voters']
            st.progress(progress)
        
        # Quick user lookup
        st.subheader("👤 User Lookup")
        lookup_id = st.text_input("Check User Status", placeholder="Enter User ID")
        if lookup_id and lookup_id.isdigit() and lookup_id in contract.eligible_users:
            user_age = contract.eligible_users[lookup_id]
            has_voted = lookup_id in contract.voted
            st.write(f"**Age**: {user_age}")
            st.write(f"**Eligible**: {'✅' if user_age >= 18 else '❌'}")
            st.write(f"**Voted**: {'✅' if has_voted else '❌'}")

# RESULTS TAB
with results_tab:
    st.header("📈 Election Results")
    
    vote_counts = contract.get_vote_counts()
    total_votes = sum(vote_counts.values())
    
    if total_votes > 0:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Bar chart of results
            fig = px.bar(
                x=list(vote_counts.keys()),
                y=list(vote_counts.values()),
                title="Delegate Vote Counts",
                labels={'x': 'Delegate', 'y': 'Votes'},
                color=list(vote_counts.values()),
                color_continuous_scale='viridis'
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Pie chart
            fig_pie = px.pie(
                values=list(vote_counts.values()),
                names=list(vote_counts.keys()),
                title="Vote Distribution"
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            st.subheader("Detailed Results")
            
            # Results table
            results_df = pd.DataFrame({
                'Delegate': list(vote_counts.keys()),
                'Votes': list(vote_counts.values()),
                'Percentage': [f"{(count/total_votes)*100:.1f}%" if total_votes > 0 else "0.0%" 
                             for count in vote_counts.values()]
            })
            
            # Sort by votes descending
            results_df = results_df.sort_values('Votes', ascending=False)
            st.dataframe(results_df, hide_index=True)
            
            # Winner announcement
            if total_votes > 0:
                winner = results_df.iloc[0]
                st.success(f"🏆 **Leading Delegate**: {winner['Delegate']} ({winner['Votes']} votes, {winner['Percentage']})")
    else:
        st.info("No votes have been cast yet.")
        st.image("https://via.placeholder.com/400x300/f0f0f0/999999?text=No+Votes+Yet", 
                caption="Cast your first vote to see results!")

# BLOCKCHAIN TAB  
with blockchain_tab:
    st.header("⛓️ Blockchain Explorer")
    
    # Blockchain statistics
    blockchain_stats = blockchain.get_blockchain_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Blocks", blockchain_stats['total_blocks'])
    with col2:
        st.metric("Transactions", blockchain_stats['total_transactions'])
    with col3:
        st.metric("Validators", blockchain_stats['unique_validators'])
    with col4:
        st.metric("Chain Valid", "✅" if blockchain_stats['is_valid'] else "❌")
    
    # Block explorer
    st.subheader("Block Explorer")
    
    if len(blockchain.chain) > 1:  # More than just genesis block
        selected_block = st.selectbox(
            "Select Block to View",
            options=range(len(blockchain.chain)),
            format_func=lambda x: f"Block #{x} - {len(blockchain.chain[x].transactions)} transactions"
        )
        
        block_details = blockchain.get_block_details(selected_block)
        if block_details:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.json(block_details)
            
            with col2:
                st.subheader("Block Summary")
                st.write(f"**Index**: {block_details['index']}")
                st.write(f"**Time**: {block_details['formatted_time']}")
                st.write(f"**Validator**: {block_details['validator']}")
                st.write(f"**Transactions**: {block_details['transaction_count']}")
                st.write(f"**Hash**: {block_details['hash'][:16]}...")
                st.write(f"**Previous Hash**: {block_details['previous_hash'][:16]}...")
    else:
        st.info("Only genesis block exists. Cast some votes to see more blocks!")
    
    # Validator history
    if blockchain.validators_history:
        st.subheader("Validator History")
        validator_df = pd.DataFrame(blockchain.validators_history)
        validator_df['formatted_time'] = pd.to_datetime(validator_df['timestamp'], unit='s')
        st.dataframe(validator_df[['validator', 'formatted_time', 'eligible_count']])

# ADMIN TAB
with admin_tab:
    st.header("⚙️ System Administration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("System Controls")
        
        if st.button("🔄 Reset System", type="secondary"):
            if st.session_state.get('confirm_reset', False):
                # Reset everything
                st.session_state.contract = VotingSmartContract()
                st.session_state.blockchain = Blockchain(st.session_state.contract)
                st.session_state.vote_history = []
                st.session_state.confirm_reset = False
                st.success("System reset successfully!")
                st.experimental_rerun()
            else:
                st.session_state.confirm_reset = True
                st.warning("Click again to confirm reset")
        
        # Test scenarios
        st.subheader("🧪 Test Scenarios")
        
        if st.button("Test: Underage Voter"):
            try:
                blockchain.add_transaction('999', 'D1')
                contract.eligible_users['999'] = 16  # Set age to 16
                st.error("Should have failed!")
            except ValueError as e:
                st.success(f"✅ Correctly rejected: {e}")
        
        if st.button("Test: Invalid Delegate"):
            try:
                blockchain.add_transaction('998', 'D6')  # Invalid delegate
                st.error("Should have failed!")
            except ValueError as e:
                st.success(f"✅ Correctly rejected: {e}")
        
        if st.button("Test: Duplicate Vote"):
            if contract.voted:
                duplicate_voter = list(contract.voted)[0]
                try:
                    blockchain.add_transaction(duplicate_voter, 'D1')
                    st.error("Should have failed!")
                except ValueError as e:
                    st.success(f"✅ Correctly rejected: {e}")
            else:
                st.info("No voters to test duplicate with yet")
    
    with col2:
        st.subheader("Vote History Log")
        
        if st.session_state.vote_history:
            history_df = pd.DataFrame(st.session_state.vote_history)
            history_df['formatted_time'] = pd.to_datetime(history_df['timestamp'], unit='s')
            
            # Show recent attempts
            display_cols = ['formatted_time', 'user_id', 'delegate', 'success']
            if 'error' in history_df.columns:
                display_cols.append('error')
            if 'block_index' in history_df.columns:
                display_cols.append('block_index')
                
            st.dataframe(
                history_df[display_cols].tail(10),
                hide_index=True
            )
        else:
            st.info("No voting history yet")
        
        # User management
        st.subheader("👥 User Management")
        
        # Show sample users
        sample_users = {k: v for k, v in list(contract.eligible_users.items())[:10]}
        st.write("**Sample Users (first 10):**")
        for uid, age in sample_users.items():
            voted_status = "✅" if uid in contract.voted else "❌"
            eligible_status = "✅" if age >= 18 else "❌"
            st.write(f"User {uid}: Age {age}, Eligible {eligible_status}, Voted {voted_status}")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        🔐 Secure Blockchain Voting System | 
        Transparency through Technology | 
        Every Vote Counts, Every Vote Matters
    </div>
    """, 
    unsafe_allow_html=True
)
