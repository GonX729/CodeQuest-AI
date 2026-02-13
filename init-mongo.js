// CodeQuest AI - MongoDB Initialization Script
// Creates database, user, and initial collections with indexes

// Switch to the codequest database
db = db.getSiblingDB('codequest');

// Create application user with read/write access
db.createUser({
  user: 'codequest',
  pwd: 'codequest_pass',
  roles: [
    {
      role: 'readWrite',
      db: 'codequest'
    }
  ]
});

print('✅ Created application user: codequest');

// Create collections with validation schemas
db.createCollection('users', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['email', 'username', 'hashed_password'],
      properties: {
        email: {
          bsonType: 'string',
          description: 'User email address - required and must be unique'
        },
        username: {
          bsonType: 'string',
          description: 'Username - required and must be unique'
        },
        hashed_password: {
          bsonType: 'string',
          description: 'Bcrypt hashed password'
        },
        role: {
          enum: ['student', 'teacher', 'admin'],
          description: 'User role'
        },
        is_active: {
          bsonType: 'bool'
        },
        is_verified: {
          bsonType: 'bool'
        },
        profile: {
          bsonType: 'object',
          description: 'Embedded user profile'
        }
      }
    }
  }
});

db.createCollection('challenges', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['title', 'slug', 'description', 'game_mode', 'category'],
      properties: {
        title: {
          bsonType: 'string'
        },
        slug: {
          bsonType: 'string'
        },
        game_mode: {
          enum: ['code_maze', 'bug_hunter', 'algo_rush', 'syntax_clash', 'build_run', 'ai_duel']
        },
        difficulty: {
          enum: ['easy', 'medium', 'hard', 'expert']
        }
      }
    }
  }
});

db.createCollection('submissions');
db.createCollection('badges');
db.createCollection('user_progress');
db.createCollection('learning_paths');
db.createCollection('user_learning_paths');
db.createCollection('matches');
db.createCollection('leaderboards');
db.createCollection('tournaments');
db.createCollection('tournament_participants');
db.createCollection('daily_challenges');

print('✅ Created all collections');

// Create indexes for optimal query performance

// Users indexes
db.users.createIndex({ email: 1 }, { unique: true });
db.users.createIndex({ username: 1 }, { unique: true });
db.users.createIndex({ 'profile.skill_level': 1 });
db.users.createIndex({ is_active: 1 });
db.users.createIndex({ created_at: -1 });

// Challenges indexes
db.challenges.createIndex({ slug: 1 }, { unique: true });
db.challenges.createIndex({ game_mode: 1 });
db.challenges.createIndex({ difficulty: 1 });
db.challenges.createIndex({ category: 1 });
db.challenges.createIndex({ is_active: 1 });
db.challenges.createIndex({ game_mode: 1, difficulty: 1, is_active: 1 });
db.challenges.createIndex(
  { title: 'text', description: 'text', tags: 'text' },
  { weights: { title: 10, tags: 5, description: 1 } }
);

// Submissions indexes
db.submissions.createIndex({ user_id: 1 });
db.submissions.createIndex({ challenge_id: 1 });
db.submissions.createIndex({ user_id: 1, challenge_id: 1 });
db.submissions.createIndex({ status: 1 });
db.submissions.createIndex({ created_at: -1 });
db.submissions.createIndex({ user_id: 1, created_at: -1 });

// Badges indexes
db.badges.createIndex({ name: 1 }, { unique: true });
db.badges.createIndex({ slug: 1 }, { unique: true });
db.badges.createIndex({ rarity: 1 });
db.badges.createIndex({ is_active: 1 });

// User progress indexes
db.user_progress.createIndex({ user_id: 1 });
db.user_progress.createIndex({ user_id: 1, progress_type: 1, progress_key: 1 }, { unique: true });

// Learning paths indexes
db.learning_paths.createIndex({ slug: 1 }, { unique: true });
db.learning_paths.createIndex({ difficulty: 1 });
db.learning_paths.createIndex({ is_active: 1 });
db.learning_paths.createIndex({ is_featured: 1 });

// User learning paths indexes
db.user_learning_paths.createIndex({ user_id: 1 });
db.user_learning_paths.createIndex({ path_id: 1 });
db.user_learning_paths.createIndex({ user_id: 1, path_id: 1 }, { unique: true });
db.user_learning_paths.createIndex({ is_completed: 1 });

// Matches indexes
db.matches.createIndex({ room_id: 1 }, { unique: true });
db.matches.createIndex({ status: 1 });
db.matches.createIndex({ challenge_id: 1 });
db.matches.createIndex({ match_type: 1, status: 1 });
db.matches.createIndex({ 'player1.user_id': 1 });
db.matches.createIndex({ 'player2.user_id': 1 });
db.matches.createIndex({ created_at: -1 });

// Leaderboards indexes
db.leaderboards.createIndex({ board_type: 1 });
db.leaderboards.createIndex({ board_type: 1, period: 1 }, { unique: true });

// Tournaments indexes
db.tournaments.createIndex({ slug: 1 }, { unique: true });
db.tournaments.createIndex({ status: 1 });
db.tournaments.createIndex({ tournament_start: 1 });

// Tournament participants indexes
db.tournament_participants.createIndex({ tournament_id: 1 });
db.tournament_participants.createIndex({ user_id: 1 });
db.tournament_participants.createIndex({ tournament_id: 1, user_id: 1 }, { unique: true });

// Daily challenges indexes
db.daily_challenges.createIndex({ date: 1 }, { unique: true });
db.daily_challenges.createIndex({ challenge_id: 1 });

print('✅ Created all indexes');

// Insert default badges
db.badges.insertMany([
  {
    name: 'First Steps',
    slug: 'first-steps',
    description: 'Complete your first challenge',
    icon_url: '/badges/first-steps.svg',
    color: '#22C55E',
    rarity: 'common',
    category: 'milestone',
    xp_reward: 50,
    criteria: { criteria_type: 'challenges_completed', target_value: 1, comparison: 'gte' },
    is_active: true,
    is_secret: false,
    times_awarded: 0,
    created_at: new Date(),
    updated_at: new Date()
  },
  {
    name: 'Code Warrior',
    slug: 'code-warrior',
    description: 'Complete 50 challenges',
    icon_url: '/badges/code-warrior.svg',
    color: '#3B82F6',
    rarity: 'uncommon',
    category: 'milestone',
    xp_reward: 200,
    criteria: { criteria_type: 'challenges_completed', target_value: 50, comparison: 'gte' },
    is_active: true,
    is_secret: false,
    times_awarded: 0,
    created_at: new Date(),
    updated_at: new Date()
  },
  {
    name: 'Bug Slayer',
    slug: 'bug-slayer',
    description: 'Fix 25 bugs in Bug Hunter mode',
    icon_url: '/badges/bug-slayer.svg',
    color: '#EF4444',
    rarity: 'rare',
    category: 'game_mode',
    xp_reward: 300,
    criteria: { criteria_type: 'challenges_completed', target_value: 25, game_mode: 'bug_hunter', comparison: 'gte' },
    is_active: true,
    is_secret: false,
    times_awarded: 0,
    created_at: new Date(),
    updated_at: new Date()
  },
  {
    name: 'Streak Master',
    slug: 'streak-master',
    description: 'Maintain a 30-day streak',
    icon_url: '/badges/streak-master.svg',
    color: '#F59E0B',
    rarity: 'epic',
    category: 'dedication',
    xp_reward: 500,
    criteria: { criteria_type: 'streak_days', target_value: 30, comparison: 'gte' },
    is_active: true,
    is_secret: false,
    times_awarded: 0,
    created_at: new Date(),
    updated_at: new Date()
  },
  {
    name: 'Legend',
    slug: 'legend',
    description: 'Reach level 100',
    icon_url: '/badges/legend.svg',
    color: '#8B5CF6',
    rarity: 'legendary',
    category: 'milestone',
    xp_reward: 1000,
    criteria: { criteria_type: 'level_reached', target_value: 100, comparison: 'gte' },
    is_active: true,
    is_secret: false,
    times_awarded: 0,
    created_at: new Date(),
    updated_at: new Date()
  }
]);

print('✅ Inserted default badges');

print('');
print('🎉 MongoDB initialization complete!');
print('   Database: codequest');
print('   User: codequest');
print('   Collections and indexes created successfully');
