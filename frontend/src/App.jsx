import React, { useState, useEffect, useRef } from 'react';

// API URL configuration - supports both local and production environments
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const WS_URL = API_URL.replace('http', 'ws');

function App() {
  // Player selection state
  const [selectedPlayer, setSelectedPlayer] = useState(null);
  
  // WebSocket connection state
  const [ws, setWs] = useState(null);
  const [connectionStatus, setConnectionStatus] = useState('disconnected');
  const [waitingForOpponent, setWaitingForOpponent] = useState(false);
  const [statusMessage, setStatusMessage] = useState('');
  
  // Game state from server
  const [gameState, setGameState] = useState(null);
  
  // Keyboard input tracking
  const keysPressed = useRef({});
  
  // Canvas reference
  const canvasRef = useRef(null);
  
  // ==================== WEBSOCKET CONNECTION ====================
  
  useEffect(() => {
    if (!selectedPlayer) return;
    
    // Create WebSocket connection
    const websocket = new WebSocket(`${WS_URL}/ws/${selectedPlayer}`);
    
    websocket.onopen = () => {
      console.log(`Connected as ${selectedPlayer}`);
      setConnectionStatus('connected');
      setStatusMessage(`Connected as ${selectedPlayer}`);
      
      // Force keyboard setup after connection is confirmed open
      setWs(websocket);
    };
    
    websocket.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        
        // Handle different message types
        switch (message.type) {
          case 'connected':
            setWaitingForOpponent(message.waiting_for_opponent);
            if (message.waiting_for_opponent) {
              setStatusMessage('Waiting for opponent to join...');
            }
            break;
          
          case 'waiting':
            setWaitingForOpponent(true);
            setStatusMessage(message.message || 'Waiting for opponent...');
            if (message.state) {
              setGameState(message.state);
            }
            break;
          
          case 'game_start':
            setWaitingForOpponent(false);
            setStatusMessage('Game started! Use W/S or Arrow keys to control your paddle.');
            if (message.state) {
              setGameState(message.state);
            }
            break;
          
          case 'game_state':
            // console.log('[DEBUG] Received game state:', message.state); // Too spammy at 60fps
            setGameState(message.state);
            setWaitingForOpponent(false);
            
            // Show scoring events
            if (message.event === 'player1_scored') {
              setStatusMessage('Player 1 scored! 🎉');
              setTimeout(() => setStatusMessage(''), 2000);
            } else if (message.event === 'player2_scored') {
              setStatusMessage('Player 2 scored! 🎉');
              setTimeout(() => setStatusMessage(''), 2000);
            }
            break;
          
          case 'player_disconnected':
            setWaitingForOpponent(true);
            setStatusMessage(message.message || 'Opponent disconnected');
            break;
          
          case 'game_reset':
            setGameState(message.state);
            setStatusMessage('Game reset!');
            setTimeout(() => setStatusMessage(''), 2000);
            break;
          
          case 'error':
            setStatusMessage(`Error: ${message.message}`);
            setConnectionStatus('error');
            break;
        }
      } catch (error) {
        console.error('Error parsing message:', error);
      }
    };
    
    websocket.onerror = (error) => {
      console.error('WebSocket error:', error);
      setConnectionStatus('error');
      setStatusMessage('Connection error. Please refresh the page.');
    };
    
    websocket.onclose = () => {
      console.log('WebSocket disconnected');
      setConnectionStatus('disconnected');
      setStatusMessage('Disconnected from server');
      setWaitingForOpponent(false);
      setWs(null); // Clear ws state on disconnect
    };
    
    // Don't set ws here - wait for onopen to confirm connection
    // setWs(websocket);
    
    // Cleanup on unmount
    return () => {
      if (websocket.readyState === WebSocket.OPEN) {
        websocket.close();
      }
    };
  }, [selectedPlayer]);
  
  // ==================== KEYBOARD CONTROLS ====================
  
  useEffect(() => {
    console.log('[DEBUG] Keyboard effect - WS:', ws ? 'exists' : 'null', 'ReadyState:', ws?.readyState, 'Player:', selectedPlayer);
    
    if (!ws || ws.readyState !== WebSocket.OPEN) {
      console.log('[DEBUG] Keyboard NOT attached - WS not ready');
      return;
    }

    console.log('[DEBUG] Keyboard listeners attached!');
    
    const handleKeyDown = (e) => {
      // Prevent default scrolling behavior
      if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'w', 's', 'a', 'd'].includes(e.key)) {
        e.preventDefault();
      }
      
      keysPressed.current[e.key] = true;
      
      // Send paddle movement to server
      console.log('[DEBUG] Key pressed:', e.key, 'Player:', selectedPlayer, 'WS State:', ws.readyState);
      
      if (selectedPlayer === 'player1') {
        if (e.key === 'w' || e.key === 'W') {
          console.log('[DEBUG] Sending: up');
          ws.send(JSON.stringify({ type: 'move', direction: 'up' }));
        } else if (e.key === 's' || e.key === 'S') {
          console.log('[DEBUG] Sending: down');
          ws.send(JSON.stringify({ type: 'move', direction: 'down' }));
        } else if (e.key === 'a' || e.key === 'A') {
          console.log('[DEBUG] Sending: left');
          ws.send(JSON.stringify({ type: 'move', direction: 'left' }));
        } else if (e.key === 'd' || e.key === 'D') {
          console.log('[DEBUG] Sending: right');
          ws.send(JSON.stringify({ type: 'move', direction: 'right' }));
        }
      } else if (selectedPlayer === 'player2') {
        if (e.key === 'ArrowUp') {
          console.log('[DEBUG] Sending: up');
          ws.send(JSON.stringify({ type: 'move', direction: 'up' }));
        } else if (e.key === 'ArrowDown') {
          console.log('[DEBUG] Sending: down');
          ws.send(JSON.stringify({ type: 'move', direction: 'down' }));
        } else if (e.key === 'ArrowLeft') {
          console.log('[DEBUG] Sending: left');
          ws.send(JSON.stringify({ type: 'move', direction: 'left' }));
        } else if (e.key === 'ArrowRight') {
          console.log('[DEBUG] Sending: right');
          ws.send(JSON.stringify({ type: 'move', direction: 'right' }));
        }
      }
    };
    
    const handleKeyUp = (e) => {
      keysPressed.current[e.key] = false;
    };
    
    window.addEventListener('keydown', handleKeyDown);
    window.addEventListener('keyup', handleKeyUp);
    
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      window.removeEventListener('keyup', handleKeyUp);
    };
  }, [ws, selectedPlayer]);
  
  // ==================== CANVAS RENDERING ====================
  
  useEffect(() => {
    if (!canvasRef.current || !gameState) return;
    
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    
    // console.log('[DEBUG] Rendering - P1:', gameState.player1_x, gameState.player1_y, 'P2:', gameState.player2_x, gameState.player2_y); // Too spammy
    
    // Clear canvas
    ctx.fillStyle = '#1a1a2e';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Draw center line
    ctx.strokeStyle = '#ffffff33';
    ctx.lineWidth = 2;
    ctx.setLineDash([10, 10]);
    ctx.beginPath();
    ctx.moveTo(canvas.width / 2, 0);
    ctx.lineTo(canvas.width / 2, canvas.height);
    ctx.stroke();
    ctx.setLineDash([]);
    
    // Draw Player 1 paddle (blue)
    ctx.fillStyle = '#3b82f6';
    ctx.fillRect(gameState.player1_x, gameState.player1_y, gameState.paddle_width, gameState.paddle_height);
    
    // Draw Player 2 paddle (red)
    ctx.fillStyle = '#ef4444';
    ctx.fillRect(gameState.player2_x, gameState.player2_y, gameState.paddle_width, gameState.paddle_height);
    
    // Draw ball (white)
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(
      gameState.ball_x + gameState.ball_size / 2,
      gameState.ball_y + gameState.ball_size / 2,
      gameState.ball_size / 2,
      0,
      Math.PI * 2
    );
    ctx.fill();
    
    // Draw scores
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 48px Arial';
    ctx.textAlign = 'center';
    ctx.fillText(gameState.score_player1, canvas.width / 4, 60);
    ctx.fillText(gameState.score_player2, (canvas.width * 3) / 4, 60);
    
    // Draw AI prediction indicators (ghosted targets)
    if (gameState.predicted_y_player1) {
      ctx.fillStyle = 'rgba(59, 130, 246, 0.3)';
      ctx.fillRect(gameState.player1_x, gameState.predicted_y_player1 - 2, gameState.paddle_width, 4);
    }
    if (gameState.predicted_y_player2) {
      ctx.fillStyle = 'rgba(239, 68, 68, 0.3)';
      ctx.fillRect(gameState.player2_x, gameState.predicted_y_player2 - 2, gameState.paddle_width, 4);
    }
    
    // Draw rally counter
    if (gameState.rally_count > 0) {
      ctx.fillStyle = '#fbbf24';
      ctx.font = 'bold 24px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(`Rally: ${gameState.rally_count}`, canvas.width / 2, 100);
    }
    
    // Draw speed indicator
    if (gameState.ball_speed_multiplier > 1.0) {
      ctx.fillStyle = '#ef4444';
      ctx.font = 'bold 18px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(`Speed: ${gameState.ball_speed_multiplier}x`, canvas.width / 2, 130);
    }
    
  }, [gameState]);
  
  // ==================== PLAYER SELECTION SCREEN ====================
  
  if (!selectedPlayer) {
  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
        padding: '2rem'
    }}>
        <div style={{
        background: 'rgba(255, 255, 255, 0.95)',
        backdropFilter: 'blur(10px)',
          borderRadius: '24px',
          padding: '3rem',
          boxShadow: '0 20px 60px rgba(0, 0, 0, 0.3)',
          maxWidth: '500px',
          width: '100%',
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>🏓</div>
          
          <h1 style={{
            fontSize: '2.5rem',
            fontWeight: '800',
            margin: '0 0 0.5rem',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            backgroundClip: 'text'
          }}>
            Multiplayer Pong
          </h1>
          
          <p style={{
            fontSize: '1.125rem',
            color: '#6b7280',
            marginBottom: '2rem'
          }}>
            Choose your player to start the game
          </p>
          
          <div style={{
            display: 'grid',
            gap: '1rem',
            marginBottom: '2rem'
          }}>
            <button
              onClick={() => setSelectedPlayer('player1')}
              style={{
                padding: '1.5rem',
                background: 'linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)',
                color: 'white',
                border: 'none',
                borderRadius: '16px',
                fontSize: '1.25rem',
                fontWeight: '700',
                cursor: 'pointer',
                transition: 'all 0.3s ease',
                boxShadow: '0 8px 20px rgba(59, 130, 246, 0.3)'
              }}
              onMouseOver={(e) => {
                e.target.style.transform = 'translateY(-2px)';
                e.target.style.boxShadow = '0 12px 30px rgba(59, 130, 246, 0.4)';
              }}
              onMouseOut={(e) => {
                e.target.style.transform = 'translateY(0)';
                e.target.style.boxShadow = '0 8px 20px rgba(59, 130, 246, 0.3)';
              }}
            >
              🎮 Player 1 (Blue Paddle)
              <div style={{ fontSize: '0.875rem', marginTop: '0.5rem', opacity: 0.9 }}>
                Controls: W/A/S/D (up/left/down/right)
              </div>
            </button>
            
              <button
              onClick={() => setSelectedPlayer('player2')}
                style={{
                padding: '1.5rem',
                background: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
                  color: 'white',
                  border: 'none',
                borderRadius: '16px',
                fontSize: '1.25rem',
                fontWeight: '700',
                cursor: 'pointer',
                  transition: 'all 0.3s ease',
                boxShadow: '0 8px 20px rgba(239, 68, 68, 0.3)'
              }}
              onMouseOver={(e) => {
                e.target.style.transform = 'translateY(-2px)';
                e.target.style.boxShadow = '0 12px 30px rgba(239, 68, 68, 0.4)';
              }}
              onMouseOut={(e) => {
                e.target.style.transform = 'translateY(0)';
                e.target.style.boxShadow = '0 8px 20px rgba(239, 68, 68, 0.3)';
              }}
            >
              🎮 Player 2 (Red Paddle)
              <div style={{ fontSize: '0.875rem', marginTop: '0.5rem', opacity: 0.9 }}>
                Controls: Arrow Keys (↑/←/↓/→)
              </div>
          </button>
        </div>

          <div style={{
            padding: '1rem',
            background: 'linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)',
            borderRadius: '12px',
            fontSize: '0.875rem',
            color: '#64748b',
            textAlign: 'left'
          }}>
            <div style={{ fontWeight: '700', marginBottom: '0.5rem' }}>📝 Instructions:</div>
            <ul style={{ margin: '0', paddingLeft: '1.25rem' }}>
              <li>Open this page in TWO browser tabs/windows</li>
              <li>Select Player 1 in one tab, Player 2 in another</li>
              <li>Game starts when both players connect</li>
              <li>First to 10 points wins!</li>
            </ul>
            </div>
          </div>
            </div>
    );
  }

  // ==================== GAME SCREEN ====================

  return (
          <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)',
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
      padding: '2rem'
    }}>
      {/* Header */}
      <div style={{
              marginBottom: '1.5rem',
        textAlign: 'center'
      }}>
        <h1 style={{
          fontSize: '2rem',
          fontWeight: '800',
          color: 'white',
          margin: '0 0 0.5rem',
          textShadow: '0 2px 10px rgba(0, 0, 0, 0.5)'
        }}>
          🏓 Multiplayer Pong
        </h1>
        
        {/* Connection Status */}
        <div style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.5rem',
          padding: '0.5rem 1rem',
          background: connectionStatus === 'connected' 
            ? 'rgba(16, 185, 129, 0.2)' 
            : connectionStatus === 'error'
            ? 'rgba(239, 68, 68, 0.2)'
            : 'rgba(107, 114, 128, 0.2)',
          border: `2px solid ${
            connectionStatus === 'connected' 
              ? '#10b981' 
              : connectionStatus === 'error'
              ? '#ef4444'
              : '#6b7280'
          }`,
                    borderRadius: '12px',
          color: 'white',
          fontSize: '0.875rem',
          fontWeight: '600'
        }}>
          <div style={{
            width: '8px',
            height: '8px',
            borderRadius: '50%',
            background: connectionStatus === 'connected' ? '#10b981' : '#ef4444',
            animation: connectionStatus === 'connected' ? 'pulse 2s infinite' : 'none'
          }}></div>
          {selectedPlayer === 'player1' ? '🔵 Player 1' : '🔴 Player 2'}
          {connectionStatus === 'connected' ? ' • Connected' : ' • Disconnected'}
              </div>
              </div>

      {/* Auto-Play Notice & AI Stats */}
      <div style={{
        marginBottom: '1rem',
        padding: '1rem 1.5rem',
        background: 'linear-gradient(135deg, rgba(139, 92, 246, 0.3) 0%, rgba(59, 130, 246, 0.3) 100%)',
        border: '2px solid #8b5cf6',
        borderRadius: '12px',
        color: 'white',
        fontSize: '1rem',
        fontWeight: '600',
        textAlign: 'center',
        maxWidth: '800px'
      }}>
        <div style={{ marginBottom: '0.5rem' }}>
          🤖 ADVANCED AI AUTO-PLAY MODE
        </div>
        {gameState && (
          <div style={{ 
            fontSize: '0.875rem', 
            display: 'flex', 
            gap: '1.5rem', 
            justifyContent: 'center',
            flexWrap: 'wrap',
            marginTop: '0.75rem',
            opacity: 0.9
          }}>
            <span>🎯 Rally: <strong>{gameState.rally_count}</strong></span>
            <span>🏆 Best: <strong>{gameState.max_rally}</strong></span>
            <span>⚡ Speed: <strong>{gameState.ball_speed_multiplier}x</strong></span>
            <span>🧠 AI Accuracy: <strong>{Math.round(gameState.ai_difficulty * 100)}%</strong></span>
          </div>
        )}
      </div>
      
      {/* Status Message */}
      {statusMessage && (
        <div style={{
          marginBottom: '1rem',
          padding: '1rem 1.5rem',
          background: waitingForOpponent 
            ? 'rgba(251, 191, 36, 0.2)' 
            : 'rgba(16, 185, 129, 0.2)',
          border: `2px solid ${waitingForOpponent ? '#fbbf24' : '#10b981'}`,
          borderRadius: '12px',
          color: 'white',
          fontSize: '0.9375rem',
          fontWeight: '600',
          textAlign: 'center',
          maxWidth: '800px'
        }}>
          {statusMessage}
        </div>
      )}

      {/* Game Canvas */}
      <div 
                    style={{
          position: 'relative',
          boxShadow: '0 20px 60px rgba(0, 0, 0, 0.5)',
          borderRadius: '8px',
          overflow: 'hidden',
          border: '4px solid rgba(255, 255, 255, 0.1)',
          outline: 'none'
        }}
        tabIndex={0}
        onFocus={() => console.log('[DEBUG] Canvas focused - ready for input')}
        onClick={(e) => e.currentTarget.focus()}
      >
        <canvas
          ref={canvasRef}
          width={800}
          height={600}
                    style={{
            display: 'block',
            maxWidth: '100%',
            height: 'auto',
            cursor: 'pointer'
          }}
        />
        
        {/* Waiting Overlay */}
        {waitingForOpponent && (
        <div style={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: 'rgba(0, 0, 0, 0.8)',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            color: 'white'
          }}>
            <div style={{
              width: '50px',
              height: '50px',
              border: '4px solid rgba(255, 255, 255, 0.3)',
              borderTop: '4px solid white',
                borderRadius: '50%',
                animation: 'spin 1s linear infinite',
              marginBottom: '1rem'
              }}></div>
            <div style={{
                fontSize: '1.5rem', 
                fontWeight: '700',
              marginBottom: '0.5rem'
            }}>
              Waiting for Opponent...
            </div>
            <div style={{
              fontSize: '1rem',
              opacity: 0.8
            }}>
              Open another tab and select the other player
                        </div>
                      </div>
        )}
                      </div>

      {/* Controls Info */}
                      <div style={{
        marginTop: '1.5rem',
                        display: 'flex',
        gap: '2rem',
        flexWrap: 'wrap',
        justifyContent: 'center'
      }}>
                        <div style={{
          padding: '1rem 1.5rem',
          background: selectedPlayer === 'player1' 
            ? 'rgba(59, 130, 246, 0.2)' 
            : 'rgba(255, 255, 255, 0.05)',
          border: `2px solid ${selectedPlayer === 'player1' ? '#3b82f6' : 'rgba(255, 255, 255, 0.1)'}`,
          borderRadius: '12px',
                            color: 'white',
          textAlign: 'center'
        }}        >
          <div style={{ fontSize: '1.5rem', marginBottom: '0.5rem' }}>🔵</div>
          <div style={{ fontWeight: '700', marginBottom: '0.25rem' }}>Player 1</div>
          <div style={{ fontSize: '0.875rem', opacity: 0.8 }}>W/A/S/D keys</div>
          <div style={{ fontSize: '0.75rem', opacity: 0.6, marginTop: '0.25rem' }}>
            (up/left/down/right)
                        </div>
                      </div>

                      <div style={{
          padding: '1rem 1.5rem',
          background: selectedPlayer === 'player2' 
            ? 'rgba(239, 68, 68, 0.2)' 
            : 'rgba(255, 255, 255, 0.05)',
          border: `2px solid ${selectedPlayer === 'player2' ? '#ef4444' : 'rgba(255, 255, 255, 0.1)'}`,
          borderRadius: '12px',
          color: 'white',
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '1.5rem', marginBottom: '0.5rem' }}>🔴</div>
          <div style={{ fontWeight: '700', marginBottom: '0.25rem' }}>Player 2</div>
          <div style={{ fontSize: '0.875rem', opacity: 0.8 }}>Arrow keys</div>
          <div style={{ fontSize: '0.75rem', opacity: 0.6, marginTop: '0.25rem' }}>
            (↑/←/↓/→)
          </div>
        </div>
                      </div>

      {/* Mouse Control Buttons */}
                      <div style={{
        marginTop: '1rem',
                        display: 'flex',
                        gap: '0.5rem',
        justifyContent: 'center',
                        flexWrap: 'wrap'
                      }}>
                        <button
          onMouseDown={() => ws && ws.send(JSON.stringify({ type: 'move', direction: 'up' }))}
                          style={{
            padding: '0.75rem 1.5rem',
            background: 'rgba(255, 255, 255, 0.1)',
            border: '2px solid rgba(255, 255, 255, 0.3)',
            borderRadius: '8px',
                            color: 'white',
            fontSize: '0.875rem',
            fontWeight: '600',
            cursor: 'pointer',
            transition: 'all 0.2s'
          }}
          onMouseOver={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.2)'}
          onMouseOut={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.1)'}
        >
          ↑ Up
        </button>
        <button
          onMouseDown={() => ws && ws.send(JSON.stringify({ type: 'move', direction: 'left' }))}
          style={{
            padding: '0.75rem 1.5rem',
            background: 'rgba(255, 255, 255, 0.1)',
            border: '2px solid rgba(255, 255, 255, 0.3)',
                            borderRadius: '8px',
            color: 'white',
                            fontSize: '0.875rem',
            fontWeight: '600',
                            cursor: 'pointer',
            transition: 'all 0.2s'
                          }}
          onMouseOver={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.2)'}
          onMouseOut={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.1)'}
                        >
          ← Left
                        </button>
                        <button
          onMouseDown={() => ws && ws.send(JSON.stringify({ type: 'move', direction: 'down' }))}
                          style={{
            padding: '0.75rem 1.5rem',
            background: 'rgba(255, 255, 255, 0.1)',
            border: '2px solid rgba(255, 255, 255, 0.3)',
            borderRadius: '8px',
                            color: 'white',
            fontSize: '0.875rem',
            fontWeight: '600',
            cursor: 'pointer',
            transition: 'all 0.2s'
          }}
          onMouseOver={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.2)'}
          onMouseOut={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.1)'}
        >
          ↓ Down
        </button>
        <button
          onMouseDown={() => ws && ws.send(JSON.stringify({ type: 'move', direction: 'right' }))}
          style={{
            padding: '0.75rem 1.5rem',
            background: 'rgba(255, 255, 255, 0.1)',
            border: '2px solid rgba(255, 255, 255, 0.3)',
                            borderRadius: '8px',
            color: 'white',
                            fontSize: '0.875rem',
            fontWeight: '600',
                            cursor: 'pointer',
            transition: 'all 0.2s'
                          }}
          onMouseOver={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.2)'}
          onMouseOut={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.1)'}
                        >
          → Right
                        </button>
                      </div>
      
      {/* AI Features Explanation */}
      <div style={{
        marginTop: '1rem',
        padding: '1rem 1.25rem',
        background: 'rgba(139, 92, 246, 0.1)',
        border: '1px solid rgba(139, 92, 246, 0.3)',
        borderRadius: '8px',
        color: '#a78bfa',
        fontSize: '0.8125rem',
        textAlign: 'left',
        maxWidth: '700px',
        margin: '1rem auto 0'
      }}>
        <div style={{ fontWeight: '700', marginBottom: '0.5rem', textAlign: 'center' }}>
          🤖 Advanced AI Features:
        </div>
        <ul style={{ margin: '0', paddingLeft: '1.25rem', lineHeight: '1.6' }}>
          <li><strong>Predictive AI:</strong> Simulates ball trajectory 100 frames ahead</li>
          <li><strong>Dynamic Speed:</strong> Ball accelerates with each rally hit (up to 2x)</li>
          <li><strong>Smart Mistakes:</strong> AI has 95% accuracy - occasionally misses for realism</li>
          <li><strong>Visual Indicators:</strong> Ghosted lines show where AI predicts ball will go</li>
          <li><strong>Rally Tracking:</strong> Counts consecutive hits and records best streak</li>
        </ul>
      </div>
      
      {/* Back Button */}
      <button
        onClick={() => {
          if (ws) ws.close();
          setSelectedPlayer(null);
          setGameState(null);
          setConnectionStatus('disconnected');
        }}
        style={{
          marginTop: '1.5rem',
          padding: '0.75rem 1.5rem',
          background: 'rgba(107, 114, 128, 0.3)',
          border: '2px solid rgba(255, 255, 255, 0.2)',
          borderRadius: '12px',
          color: 'white',
          fontSize: '0.9375rem',
            fontWeight: '600',
          cursor: 'pointer',
          transition: 'all 0.3s ease'
        }}
        onMouseOver={(e) => {
          e.target.style.background = 'rgba(107, 114, 128, 0.5)';
          e.target.style.borderColor = 'rgba(255, 255, 255, 0.4)';
        }}
        onMouseOut={(e) => {
          e.target.style.background = 'rgba(107, 114, 128, 0.3)';
          e.target.style.borderColor = 'rgba(255, 255, 255, 0.2)';
        }}
      >
        ← Back to Player Selection
      </button>

      {/* CSS Animations */}
      <style>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
        
        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.5; }
        }
      `}</style>
    </div>
  );
}

export default App;
