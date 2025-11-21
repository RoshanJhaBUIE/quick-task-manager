"""
Habit Accountability Tracker - FastAPI Backend
Telegram-integrated habit tracking with financial penalties
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Optional, List
import asyncio
import json
import math
from datetime import datetime
from contextlib import asynccontextmanager

# Import habit tracker
from habit_tracker import (
    initialize_bot,
    shutdown_bot,
    get_today_summary,
    get_statistics,
    manual_log_cigarette
)

# Lifespan context manager for startup and shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize Telegram bot
    print("Starting Habit Tracker Bot...")
    await initialize_bot()
    yield
    # Shutdown: Stop Telegram bot
    print("Stopping Habit Tracker Bot...")
    await shutdown_bot()

# Initialize FastAPI app
app = FastAPI(
    title="Habit Accountability Tracker API",
    description="Telegram-integrated habit tracking with financial penalties",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Enable CORS for all origins (keep existing configuration)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== GAME STATE MANAGEMENT ====================

class GameState:
    """
    Centralized game state for Pong.
    Manages paddle positions, ball position/velocity, scores, and game dimensions.
    """
    
    def __init__(self):
        # Canvas dimensions
        self.width = 800
        self.height = 600
        
        # Paddle properties
        self.paddle_width = 10
        self.paddle_height = 100
        self.paddle_speed = 8
        
        # Player 1 (left paddle) - now has x and y position
        self.player1_x = 50  # Starting x position for player 1
        self.player1_y = self.height // 2 - self.paddle_height // 2
        
        # Player 2 (right paddle) - now has x and y position
        self.player2_x = self.width - 50 - self.paddle_width  # Starting x position for player 2
        self.player2_y = self.height // 2 - self.paddle_height // 2
        
        # Ball properties
        self.ball_size = 10
        self.ball_x = self.width // 2
        self.ball_y = self.height // 2
        self.ball_speed = 5
        
        # Ball velocity (starts moving towards random player)
        import random
        angle = random.choice([
            random.uniform(-30, 30),  # Right
            random.uniform(150, 210)   # Left
        ])
        self.ball_vel_x = self.ball_speed * math.cos(math.radians(angle))
        self.ball_vel_y = self.ball_speed * math.sin(math.radians(angle))
        
        # Scores
        self.score_player1 = 0
        self.score_player2 = 0
        
        # Game status
        self.game_started = False
        self.last_update = datetime.now()
        
        # AI enhancements
        self.rally_count = 0  # Track consecutive hits
        self.max_rally = 0    # Best rally
        self.ball_speed_multiplier = 1.0  # Speed increases over time
        self.ai_difficulty = 0.95  # 95% accuracy (can miss 5% of time)
        
        # Predictive AI
        self.predicted_y_player1 = self.height // 2
        self.predicted_y_player2 = self.height // 2
    
    def reset_ball(self, direction='random'):
        """Reset ball to center with new velocity"""
        import random
        self.ball_x = self.width // 2
        self.ball_y = self.height // 2
        
        if direction == 'left':
            angle = random.uniform(150, 210)
        elif direction == 'right':
            angle = random.uniform(-30, 30)
        else:
            angle = random.choice([
                random.uniform(-30, 30),
                random.uniform(150, 210)
            ])
        
        self.ball_vel_x = self.ball_speed * math.cos(math.radians(angle))
        self.ball_vel_y = self.ball_speed * math.sin(math.radians(angle))
    
    def update_ball(self):
        """Update ball position and handle collisions"""
        # AUTO-PLAY: Move paddles to follow the ball automatically
        self.auto_move_paddles()
        
        # Update ball position
        self.ball_x += self.ball_vel_x
        self.ball_y += self.ball_vel_y
        
        # Top/bottom wall collision
        if self.ball_y <= 0 or self.ball_y >= self.height - self.ball_size:
            self.ball_vel_y *= -1
            # Keep ball in bounds
            self.ball_y = max(0, min(self.ball_y, self.height - self.ball_size))
        
        # Player 1 paddle collision
        if (self.ball_x <= self.player1_x + self.paddle_width and 
            self.ball_x + self.ball_size >= self.player1_x and
            self.player1_y <= self.ball_y + self.ball_size and 
            self.player1_y + self.paddle_height >= self.ball_y):
            
            # Increment rally counter
            self.rally_count += 1
            self.max_rally = max(self.max_rally, self.rally_count)
            
            # Gradually increase ball speed with each hit (up to 2x speed)
            self.ball_speed_multiplier = min(2.0, 1.0 + (self.rally_count * 0.02))
            
            self.ball_vel_x = abs(self.ball_vel_x) * self.ball_speed_multiplier  # Bounce right
            # Add spin based on where ball hits paddle
            relative_intersect = (self.player1_y + self.paddle_height / 2) - (self.ball_y + self.ball_size / 2)
            normalized_intersect = relative_intersect / (self.paddle_height / 2)
            bounce_angle = normalized_intersect * 45  # Max 45 degree angle
            speed = math.sqrt(self.ball_vel_x**2 + self.ball_vel_y**2)
            self.ball_vel_x = speed * math.cos(math.radians(bounce_angle))
            self.ball_vel_y = -speed * math.sin(math.radians(bounce_angle))
            self.ball_x = self.player1_x + self.paddle_width  # Prevent ball from getting stuck
        
        # Player 2 paddle collision
        if (self.ball_x + self.ball_size >= self.player2_x and 
            self.ball_x <= self.player2_x + self.paddle_width and
            self.player2_y <= self.ball_y + self.ball_size and 
            self.player2_y + self.paddle_height >= self.ball_y):
            
            # Increment rally counter
            self.rally_count += 1
            self.max_rally = max(self.max_rally, self.rally_count)
            
            # Gradually increase ball speed
            self.ball_speed_multiplier = min(2.0, 1.0 + (self.rally_count * 0.02))
            
            self.ball_vel_x = -abs(self.ball_vel_x) * self.ball_speed_multiplier  # Bounce left
            # Add spin
            relative_intersect = (self.player2_y + self.paddle_height / 2) - (self.ball_y + self.ball_size / 2)
            normalized_intersect = relative_intersect / (self.paddle_height / 2)
            bounce_angle = normalized_intersect * 45
            speed = math.sqrt(self.ball_vel_x**2 + self.ball_vel_y**2)
            self.ball_vel_x = -speed * math.cos(math.radians(bounce_angle))
            self.ball_vel_y = -speed * math.sin(math.radians(bounce_angle))
            self.ball_x = self.player2_x - self.ball_size  # Prevent ball from getting stuck
        
        # Check for scoring (ball goes out of bounds)
        if self.ball_x < 0:
            # Player 2 scores - reset rally
            self.score_player2 += 1
            rally_broken = self.rally_count
            self.rally_count = 0
            self.ball_speed_multiplier = 1.0
            self.reset_ball('left')  # Send ball towards player who lost
            return f'player2_scored_{rally_broken}'
        elif self.ball_x > self.width:
            # Player 1 scores - reset rally
            self.score_player1 += 1
            rally_broken = self.rally_count
            self.rally_count = 0
            self.ball_speed_multiplier = 1.0
            self.reset_ball('right')
            return f'player1_scored_{rally_broken}'
        
        return None
    
    def predict_ball_position(self, for_player: str):
        """
        Advanced AI: Predict where the ball will be when it reaches paddle.
        Uses physics simulation to calculate future ball position.
        """
        import random
        
        # Simulate ball movement forward in time
        sim_x = self.ball_x
        sim_y = self.ball_y
        sim_vel_x = self.ball_vel_x
        sim_vel_y = self.ball_vel_y
        
        target_x = self.player1_x if for_player == 'player1' else self.player2_x
        
        # Simulate up to 100 frames ahead
        for _ in range(100):
            sim_x += sim_vel_x
            sim_y += sim_vel_y
            
            # Handle wall bounces in simulation
            if sim_y <= 0 or sim_y >= self.height - self.ball_size:
                sim_vel_y *= -1
                sim_y = max(0, min(sim_y, self.height - self.ball_size))
            
            # Check if ball reached paddle's x position
            if for_player == 'player1' and sim_x <= target_x:
                return sim_y
            elif for_player == 'player2' and sim_x >= target_x:
                return sim_y
            
            # Ball moving away from paddle
            if (for_player == 'player1' and sim_vel_x > 0) or \
               (for_player == 'player2' and sim_vel_x < 0):
                break
        
        # Fallback to current position
        return self.ball_y
    
    def auto_move_paddles(self):
        """
        Advanced AI: Predictive paddle movement with configurable difficulty.
        AI predicts ball trajectory and occasionally makes mistakes for realism.
        """
        import random
        
        # Predict where ball will be
        self.predicted_y_player1 = self.predict_ball_position('player1')
        self.predicted_y_player2 = self.predict_ball_position('player2')
        
        # Add some randomness based on difficulty (AI can make mistakes)
        if random.random() > self.ai_difficulty:
            # AI makes a mistake - add random offset
            error = random.randint(-50, 50)
            self.predicted_y_player1 += error
            self.predicted_y_player2 += error
        
        # Player 1 paddle (left) - move toward predicted position
        paddle1_center_y = self.player1_y + self.paddle_height / 2
        target_y_1 = self.predicted_y_player1 + self.ball_size / 2
        
        if target_y_1 < paddle1_center_y - 5:  # Target is above
            self.player1_y = max(0, self.player1_y - self.paddle_speed)
        elif target_y_1 > paddle1_center_y + 5:  # Target is below
            self.player1_y = min(self.height - self.paddle_height, 
                                 self.player1_y + self.paddle_speed)
        
        # Player 2 paddle (right) - move toward predicted position
        paddle2_center_y = self.player2_y + self.paddle_height / 2
        target_y_2 = self.predicted_y_player2 + self.ball_size / 2
        
        if target_y_2 < paddle2_center_y - 5:  # Target is above
            self.player2_y = max(0, self.player2_y - self.paddle_speed)
        elif target_y_2 > paddle2_center_y + 5:  # Target is below
            self.player2_y = min(self.height - self.paddle_height, 
                                 self.player2_y + self.paddle_speed)
    
    def move_paddle(self, player: str, direction: str):
        """Move paddle in all four directions with boundary checking"""
        if player == 'player1':
            if direction == 'up':
                self.player1_y = max(0, self.player1_y - self.paddle_speed)
            elif direction == 'down':
                self.player1_y = min(self.height - self.paddle_height, 
                                     self.player1_y + self.paddle_speed)
            elif direction == 'left':
                self.player1_x = max(0, self.player1_x - self.paddle_speed)
            elif direction == 'right':
                self.player1_x = min(self.width // 2 - self.paddle_width, 
                                     self.player1_x + self.paddle_speed)  # Can't cross center line
        elif player == 'player2':
            if direction == 'up':
                self.player2_y = max(0, self.player2_y - self.paddle_speed)
            elif direction == 'down':
                self.player2_y = min(self.height - self.paddle_height, 
                                     self.player2_y + self.paddle_speed)
            elif direction == 'left':
                self.player2_x = max(self.width // 2, 
                                     self.player2_x - self.paddle_speed)  # Can't cross center line
            elif direction == 'right':
                self.player2_x = min(self.width - self.paddle_width, 
                                     self.player2_x + self.paddle_speed)
    
    def to_dict(self):
        """Convert game state to dictionary for JSON serialization"""
        return {
            'width': self.width,
            'height': self.height,
            'paddle_width': self.paddle_width,
            'paddle_height': self.paddle_height,
            'player1_x': self.player1_x,
            'player1_y': self.player1_y,
            'player2_x': self.player2_x,
            'player2_y': self.player2_y,
            'ball_x': self.ball_x,
            'ball_y': self.ball_y,
            'ball_size': self.ball_size,
            'score_player1': self.score_player1,
            'score_player2': self.score_player2,
            'game_started': self.game_started,
            'timestamp': datetime.now().isoformat(),
            # AI stats
            'rally_count': self.rally_count,
            'max_rally': self.max_rally,
            'ball_speed_multiplier': round(self.ball_speed_multiplier, 2),
            'predicted_y_player1': int(self.predicted_y_player1),
            'predicted_y_player2': int(self.predicted_y_player2),
            'ai_difficulty': self.ai_difficulty
        }

# ==================== CONNECTION MANAGER ====================

class ConnectionManager:
    """
    Manages WebSocket connections for both players.
    Handles broadcasting game state and player disconnections.
    """
    
    def __init__(self):
        self.player1: Optional[WebSocket] = None
        self.player2: Optional[WebSocket] = None
        self.player1_connected_at: Optional[datetime] = None
        self.player2_connected_at: Optional[datetime] = None
    
    async def connect(self, websocket: WebSocket, player_id: str) -> bool:
        """Connect a player and return True if successful"""
        await websocket.accept()
        
        if player_id == 'player1':
            if self.player1 is not None:
                # Player 1 already connected
                await websocket.send_json({
                    'type': 'error',
                    'message': 'Player 1 is already connected'
                })
                await websocket.close()
                return False
            self.player1 = websocket
            self.player1_connected_at = datetime.now()
            return True
        
        elif player_id == 'player2':
            if self.player2 is not None:
                # Player 2 already connected
                await websocket.send_json({
                    'type': 'error',
                    'message': 'Player 2 is already connected'
                })
                await websocket.close()
                return False
            self.player2 = websocket
            self.player2_connected_at = datetime.now()
            return True
        
        return False
    
    def disconnect(self, player_id: str):
        """Disconnect a player"""
        if player_id == 'player1':
            self.player1 = None
            self.player1_connected_at = None
        elif player_id == 'player2':
            self.player2 = None
            self.player2_connected_at = None
    
    def both_players_connected(self) -> bool:
        """Check if both players are connected"""
        return self.player1 is not None and self.player2 is not None
    
    async def broadcast(self, message: dict):
        """Send message to all connected players"""
        disconnected = []
        
        for player_id, websocket in [('player1', self.player1), ('player2', self.player2)]:
            if websocket:
                try:
                    await websocket.send_json(message)
                except Exception as e:
                    print(f"Error sending to {player_id}: {e}")
                    disconnected.append(player_id)
        
        # Clean up disconnected players
        for player_id in disconnected:
            self.disconnect(player_id)
    
    def get_connection_status(self) -> dict:
        """Get current connection status"""
        return {
            'player1_connected': self.player1 is not None,
            'player2_connected': self.player2 is not None,
            'both_connected': self.both_players_connected()
        }

# Global game state and connection manager
game_state = GameState()
connection_manager = ConnectionManager()
game_loop_task: Optional[asyncio.Task] = None

# ==================== GAME LOOP ====================

async def game_loop():
    """
    Main game loop running at ~60 FPS.
    Updates ball position, checks collisions, and broadcasts state to all players.
    """
    global game_state, connection_manager
    
    frame_rate = 60  # Target FPS
    frame_duration = 1.0 / frame_rate
    
    while True:
        try:
            # Only update game if both players are connected
            if connection_manager.both_players_connected():
                if not game_state.game_started:
                    game_state.game_started = True
                
                # Update ball physics
                scoring_event = game_state.update_ball()
                
                # Broadcast current game state
                state_message = {
                    'type': 'game_state',
                    'state': game_state.to_dict()
                }
                
                if scoring_event:
                    state_message['event'] = scoring_event
                
                await connection_manager.broadcast(state_message)
            
            else:
                # Game paused - waiting for players
                if game_state.game_started:
                    game_state.game_started = False
                    # Notify remaining player
                    await connection_manager.broadcast({
                        'type': 'waiting',
                        'message': 'Waiting for opponent to reconnect...',
                        'state': game_state.to_dict()
                    })
            
            # Maintain consistent frame rate
            await asyncio.sleep(frame_duration)
        
        except Exception as e:
            print(f"Error in game loop: {e}")
            await asyncio.sleep(0.1)

# ==================== WEBSOCKET ENDPOINT ====================

@app.websocket("/ws/{player_id}")
async def websocket_endpoint(websocket: WebSocket, player_id: str):
    """
    WebSocket endpoint for player connections.
    Handles real-time communication between server and clients.
    
    Args:
        websocket: WebSocket connection
        player_id: Either 'player1' or 'player2'
    """
    global game_loop_task, game_state
    
    # Validate player_id
    if player_id not in ['player1', 'player2']:
        await websocket.close(code=1008, reason="Invalid player_id. Must be 'player1' or 'player2'")
        return
    
    # Connect player
    connected = await connection_manager.connect(websocket, player_id)
    if not connected:
        return
    
    print(f"{player_id} connected")
    
    # Start game loop if not already running
    if game_loop_task is None or game_loop_task.done():
        game_loop_task = asyncio.create_task(game_loop())
    
    # Send initial connection confirmation
    await websocket.send_json({
        'type': 'connected',
        'player_id': player_id,
        'message': f'Connected as {player_id}',
        'waiting_for_opponent': not connection_manager.both_players_connected()
    })
    
    # Notify if waiting for opponent
    if not connection_manager.both_players_connected():
        await websocket.send_json({
            'type': 'waiting',
            'message': 'Waiting for opponent to join...'
        })
    else:
        # Both players connected - start game
        await connection_manager.broadcast({
            'type': 'game_start',
            'message': 'Both players connected! Game starting...',
            'state': game_state.to_dict()
        })
    
    try:
        # Listen for paddle movement commands
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle paddle movement
            if message.get('type') == 'move':
                direction = message.get('direction')
                print(f"[DEBUG] {player_id} move: {direction}")
                if direction in ['up', 'down', 'left', 'right']:
                    game_state.move_paddle(player_id, direction)
                    print(f"[DEBUG] Paddle moved: {player_id} -> {direction}")
            
            # Handle reset request
            elif message.get('type') == 'reset':
                game_state = GameState()
                await connection_manager.broadcast({
                    'type': 'game_reset',
                    'message': 'Game reset!',
                    'state': game_state.to_dict()
                })
    
    except WebSocketDisconnect:
        print(f"{player_id} disconnected")
        connection_manager.disconnect(player_id)
        
        # Notify other player
        await connection_manager.broadcast({
            'type': 'player_disconnected',
            'player_id': player_id,
            'message': f'{player_id} disconnected. Waiting for reconnection...'
        })
    
    except Exception as e:
        print(f"WebSocket error for {player_id}: {e}")
        connection_manager.disconnect(player_id)

# ==================== REST ENDPOINTS ====================

class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    message: str
    timestamp: str

class GameStateResponse(BaseModel):
    """Response model for game state"""
    game_state: dict
    connections: dict

@app.get("/", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint to verify the service is running
    
    Returns:
        HealthResponse: Service status
    """
    return HealthResponse(
        status="Backend is running",
        message="Real-Time Multiplayer Pong Game API is ready",
        timestamp=datetime.now().isoformat()
    )

@app.get("/api/game-state")
async def get_game_state():
    """
    REST endpoint to get current game state (for debugging).
    
    Returns:
        GameStateResponse: Current game state and connection status
    """
    return {
        'game_state': game_state.to_dict(),
        'connections': connection_manager.get_connection_status()
    }

@app.post("/api/reset-game")
async def reset_game():
    """
    REST endpoint to reset the game (for debugging/testing).
        
    Returns:
        dict: Success message
    """
    global game_state
    game_state = GameState()
    
    await connection_manager.broadcast({
        'type': 'game_reset',
        'message': 'Game reset by server',
        'state': game_state.to_dict()
    })
    
    return {
        'message': 'Game reset successfully',
        'state': game_state.to_dict()
    }

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 handler"""
    return JSONResponse(
        status_code=404,
        content={"detail": "Endpoint not found"}
    )

# ==================== HABIT TRACKER ENDPOINTS ====================

class CigaretteLog(BaseModel):
    """Request model for logging cigarette"""
    note: Optional[str] = None

@app.get("/api/habit/today")
async def get_today_habit_summary():
    """
    Get today's habit tracking summary
    
    Returns:
        dict: Today's wake-up photo status, cigarette count, and penalties
    """
    try:
        summary = get_today_summary()
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/habit/stats")
async def get_habit_statistics(days: int = 30):
    """
    Get habit tracking statistics for the last N days
    
    Args:
        days: Number of days to include (default: 30)
    
    Returns:
        dict: Statistics including total penalties, success rates, and recent days
    """
    try:
        if days < 1 or days > 365:
            raise HTTPException(status_code=400, detail="Days must be between 1 and 365")
        
        stats = get_statistics(days)
        return stats
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/habit/cigarette")
async def log_cigarette_manual(log: CigaretteLog):
    """
    Manually log a cigarette (alternative to Telegram command)
    
    Args:
        log: Cigarette log with optional note
    
    Returns:
        dict: Success message and penalty amount
    """
    try:
        success = manual_log_cigarette(log.note)
        
        if success:
            return {
                "success": True,
                "message": "Cigarette logged successfully",
                "penalty": 300
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to log cigarette")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== APPLICATION ENTRY POINT ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True,
        log_level="info"
    )
