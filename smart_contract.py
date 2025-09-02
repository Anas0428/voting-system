class VotingSmartContract:
    def __init__(self, eligible_users=None):
        self.voted = set()
        # Default: create 100 users with random ages if none provided
        if eligible_users is None:
            import random
            self.eligible_users = {}
            for i in range(1, 101):  # Creating 100 users with IDs 1-100
                user_id = str(i)
                age = random.randint(16, 65)  # Mix of eligible and ineligible
                self.eligible_users[user_id] = age
        else:
            self.eligible_users = eligible_users
        
        # Store vote records (for visualization)
        self.vote_records = {}
        self.valid_delegates = ['D1', 'D2', 'D3', 'D4', 'D5']
        
    def hash_user_id(self, user_id):
        """Hash user ID for anonymity"""
        import hashlib
        return hashlib.sha256(str(user_id).encode()).hexdigest()
        
    def can_vote(self, user_id, delegate):
        """Validate if a user can vote based on rules"""
        # Check user exists
        if user_id not in self.eligible_users:
            return False, "User ID not found"
            
        # Check age requirement
        if self.eligible_users.get(user_id, 0) < 18:
            return False, "Voter must be 18 or older"
            
        # Check if already voted
        if user_id in self.voted:
            return False, "User has already voted"
            
        # Check delegate validity
        if delegate not in self.valid_delegates:
            return False, "Invalid delegate selection"
            
        return True, "Vote is valid"
        
    def mark_voted(self, user_id, delegate=None):
        """Record a vote and mark user as having voted"""
        self.voted.add(user_id)
        if delegate:
            hashed_id = self.hash_user_id(user_id)
            self.vote_records[hashed_id] = delegate
            
    def get_vote_counts(self):
        """Return delegate vote counts"""
        counts = {delegate: 0 for delegate in self.valid_delegates}
        for delegate in self.vote_records.values():
            counts[delegate] += 1
        return counts
        
    def get_voters_stats(self):
        """Return statistics about voters"""
        total_users = len(self.eligible_users)
        eligible_voters = sum(1 for age in self.eligible_users.values() if age >= 18)
        voted = len(self.voted)
        return {
            "total_users": total_users,
            "eligible_voters": eligible_voters,
            "voted": voted,
            "turnout_percentage": (voted / eligible_voters * 100) if eligible_voters else 0
        }
